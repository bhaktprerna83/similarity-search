# Production setup

The repository now contains portable production foundations. Cloud identity/database/object/queue/rate-limit services and a selected deployment platform must be supplied; they are not provisioned by this repository.

## Authorization

Set:

```text
AUTH_ENABLED=true
OIDC_ISSUER=<exact issuer>
OIDC_AUDIENCE=<API audience>
OIDC_JWKS_URL=<JWKS URL>
ENVIRONMENT=production
CORS_ALLOWED_ORIGINS=<frontend origin>
```

Tokens must contain `sub`, `tenant_id`, and `roles` (`support_agent`, `support_manager`, `data_ingestion`, or `platform_admin`). JWT issuer/audience/signature/expiry are validated. Use an existing organizational IdP and authorization-code + PKCE in the frontend.

The frontend enables OIDC when `VITE_OIDC_AUTHORITY` and `VITE_OIDC_CLIENT_ID` are set. Register `/callback` as the redirect URI. Leave both unset for local development only.

## Ingestion

`POST /ingestion/batches` requires `data_ingestion` or `platform_admin`. `GET /ingestion/batches` requires `ingestion_read`. The included SQLite adapter is appropriate only for local/single-process use. Replace/extend `app/ingestion.py` with PostgreSQL/object-storage/queue adapters for production.

Unresolved records are quarantined. Resolved records are currently recorded; a full canonical PostgreSQL and index-promotion worker is still a deployment-specific integration.

## Rate limiting

Set `REDIS_URL` for shared Redis counters. Without it, an in-process memory fallback is used and is not suitable for multiple replicas.

## Observability

JSON operational logs are emitted. `GET /metrics` exposes Prometheus metrics. Export OpenTelemetry traces/logs/metrics to the organization's collector in the deployment platform.

Do not log bearer tokens, raw ticket text, resolution notes, or full payloads.

## Readiness

- `/health`: liveness
- `/ready`: index readiness and version
- `/metrics`: Prometheus endpoint

## Container

Build from repository root:

```powershell
docker build -f backend/Dockerfile -t solari-similarity:prod .
```
