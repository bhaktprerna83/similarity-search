import os
import time
from typing import Dict, Set

import jwt
import requests
from fastapi import Depends, Header, HTTPException


class AuthorizationContext:
    def __init__(self, subject: str, tenant_id: str, roles: Set[str], request_id: str | None = None):
        self.subject = subject
        self.tenant_id = tenant_id
        self.roles = roles
        self.request_id = request_id


def auth_enabled() -> bool:
    return os.getenv("AUTH_ENABLED", "false").lower() in {"1", "true", "yes"}


def _claims_roles(claims: Dict) -> Set[str]:
    roles = claims.get("roles", [])
    if isinstance(roles, str):
        roles = [roles]
    return set(roles)


def _jwks(jwks_url: str) -> Dict:
    response = requests.get(jwks_url, timeout=5)
    response.raise_for_status()
    return response.json()


def require_permission(permission: str):
    role_permissions = {
        "support_agent": {"search"},
        "support_manager": {"search", "operations_read"},
        "data_ingestion": {"ingestion_write", "ingestion_read"},
        "platform_admin": {"search", "operations_read", "ingestion_write", "ingestion_read", "reindex"},
    }

    def dependency(authorization: str | None = Header(default=None), x_request_id: str | None = Header(default=None)):
        if not auth_enabled():
            return AuthorizationContext("local-dev", "local", {"platform_admin"}, x_request_id)
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="Bearer access token required")

        issuer = os.getenv("OIDC_ISSUER")
        audience = os.getenv("OIDC_AUDIENCE")
        jwks_url = os.getenv("OIDC_JWKS_URL")
        if not issuer or not audience or not jwks_url:
            raise HTTPException(status_code=500, detail="OIDC configuration is incomplete")

        token = authorization.split(" ", 1)[1]
        try:
            unverified = jwt.decode(token, options={"verify_signature": False})
            kid = jwt.get_unverified_header(token).get("kid")
            keys = _jwks(jwks_url).get("keys", [])
            key = next((item for item in keys if item.get("kid") == kid), None)
            if not key:
                raise HTTPException(status_code=401, detail="Signing key not found")
            claims = jwt.decode(
                token,
                jwt.PyJWK(key).key,
                algorithms=[jwt.PyJWK(key).algorithm_name],
                issuer=issuer,
                audience=audience,
            )
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=401, detail="Invalid or expired access token") from exc

        tenant_id = claims.get("tenant_id")
        subject = claims.get("sub")
        roles = _claims_roles(claims)
        if not tenant_id or not subject:
            raise HTTPException(status_code=401, detail="Required identity claims are missing")
        allowed = any(permission in role_permissions.get(role, set()) for role in roles)
        if not allowed:
            raise HTTPException(status_code=403, detail="Insufficient permission")
        return AuthorizationContext(subject, str(tenant_id), roles, x_request_id)

    return dependency
