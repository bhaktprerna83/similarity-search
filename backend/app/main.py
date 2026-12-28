import os
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.responses import Response
from fastapi import Depends
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from .auth import AuthorizationContext, require_permission
from .ingestion import initialize_ingestion_db, router as ingestion_router
from .logging_config import configure_logging, request_id_var
from .metrics import REQUESTS, REQUEST_LATENCY, SEARCHES
from .rate_limit import RateLimiter
from .models import SimilarTicketsResponse, TicketQuery
from .search_service import SearchService


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "tickets.json"
logger = configure_logging()


def positive_float_setting(name: str, default: float) -> float:
    raw = os.getenv(name)
    try:
        value = float(raw) if raw is not None else default
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a number") from exc
    if not 0 <= value <= 1:
        raise RuntimeError(f"{name} must be between 0 and 1")
    return value


def positive_int_setting(name: str, default: int) -> int:
    raw = os.getenv(name)
    try:
        value = int(raw) if raw is not None else default
    except ValueError as exc:
        raise RuntimeError(f"{name} must be an integer") from exc
    if value <= 0:
        raise RuntimeError(f"{name} must be greater than zero")
    return value


THRESHOLD = positive_float_setting("NO_MATCH_THRESHOLD", 0.55)
MAX_REQUEST_BYTES = positive_int_setting("MAX_REQUEST_BYTES", 64 * 1024)
SEARCH_LIMIT = positive_int_setting("SEARCH_RATE_LIMIT", 60)
SEARCH_WINDOW = positive_int_setting("SEARCH_RATE_WINDOW_SECONDS", 60)
INDEX_ARTIFACT = ROOT / "data" / "index.joblib"
limiter = RateLimiter()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if INDEX_ARTIFACT.exists():
        try:
            app.state.search_service = SearchService.load_artifact(INDEX_ARTIFACT, THRESHOLD)
        except Exception:
            app.state.search_service = SearchService(DATA_PATH, THRESHOLD)
            app.state.search_service.save_artifact(INDEX_ARTIFACT)
    else:
        app.state.search_service = SearchService(DATA_PATH, THRESHOLD)
        app.state.search_service.save_artifact(INDEX_ARTIFACT)
    app.state.ready = True
    initialize_ingestion_db()
    yield


app = FastAPI(
    title="Solari Ticket Similarity Assistant",
    description="Search resolved support tickets using TF-IDF/cosine similarity and confidence gating.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if os.getenv("ENVIRONMENT", "development").lower() != "production" else None,
    redoc_url="/redoc" if os.getenv("ENVIRONMENT", "development").lower() != "production" else None,
    openapi_url="/openapi.json" if os.getenv("ENVIRONMENT", "development").lower() != "production" else None,
)


class RequestGuardMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request_id_var.set(request_id)
        started = time.perf_counter()

        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > MAX_REQUEST_BYTES:
            logger.info(
                "Request rejected",
                extra={"structured": {
                    "event": "request_rejected",
                    "method": request.method,
                    "path": request.url.path,
                    "reason": "payload_too_large",
                }},
            )
            return JSONResponse(
                status_code=413,
                headers={"X-Request-ID": request_id},
                content={"detail": f"Request body exceeds {MAX_REQUEST_BYTES} bytes"},
            )

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        REQUESTS.labels(request.method, request.url.path, str(response.status_code)).inc()
        REQUEST_LATENCY.labels(request.method, request.url.path).observe((time.perf_counter() - started))
        logger.info(
            "Request completed",
            extra={"structured": {
                "event": "request_completed",
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": round((time.perf_counter() - started) * 1000, 3),
            }},
        )
        return response


app.add_middleware(RequestGuardMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ingestion_router)


@app.get("/health", tags=["Operations"], summary="Check API health")
def health():
    """Liveness check."""
    return {"status": "healthy"}


@app.get("/ready", tags=["Operations"], summary="Check API readiness")
def ready():
    if not getattr(app.state, "ready", False):
        return JSONResponse(status_code=503, content={"status": "not_ready"})
    return {"status": "ready", "index_version": app.state.search_service.index_version}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post(
    "/similar-tickets",
    response_model=SimilarTicketsResponse,
    tags=["Similarity"],
    summary="Find similar resolved tickets",
)
def similar_tickets(
    ticket: TicketQuery,
    principal: AuthorizationContext = Depends(require_permission("search")),
):
    """Rank historical tickets and apply the configured no-match threshold."""
    limit_key = f"{principal.tenant_id}:{principal.subject}:search"
    if not limiter.allow(limit_key, SEARCH_LIMIT, SEARCH_WINDOW):
        return JSONResponse(
            status_code=429,
            headers={"Retry-After": str(SEARCH_WINDOW)},
            content={"detail": "Search rate limit exceeded"},
        )
    result = app.state.search_service.search(
        ticket.subject,
        ticket.description,
        ticket.k,
        ticket.category,
    )
    SEARCHES.labels(result["status"]).inc()
    logger.info(
        "Similarity search completed",
        extra={"structured": {
            "event": "similarity_search_completed",
            "status": result["status"],
            "top_score": result["top_score"],
            "threshold": result["threshold"],
            "matched_ids": [match["ticket_id"] for match in result["matches"]],
            "index_version": app.state.search_service.index_version,
            "k": ticket.k,
        }},
    )
    return result
