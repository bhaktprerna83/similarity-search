import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .auth import AuthorizationContext, require_permission
from .metrics import INGESTION_RECORDS


router = APIRouter(prefix="/ingestion", tags=["Ingestion"])


class IngestionTicket(BaseModel):
    source_ticket_id: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    subject: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=4000)
    resolution_notes: str = Field(max_length=8000)
    tags: List[str] = Field(default_factory=list)
    status: str = Field(min_length=1, max_length=30)
    created_at: Optional[str] = None
    idempotency_key: Optional[str] = None


class IngestionBatch(BaseModel):
    source: str = Field(min_length=1, max_length=100)
    tickets: List[IngestionTicket] = Field(min_length=1, max_length=1000)


def database_path() -> Path:
    path = Path(os.getenv("INGESTION_DB_PATH", "data/ingestion.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect():
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    return connection


def initialize_ingestion_db():
    with connect() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_records (
                id TEXT PRIMARY KEY,
                tenant_id TEXT NOT NULL,
                source TEXT NOT NULL,
                source_ticket_id TEXT NOT NULL,
                idempotency_key TEXT,
                status TEXT NOT NULL,
                payload TEXT NOT NULL,
                received_at TEXT NOT NULL,
                UNIQUE(tenant_id, source, source_ticket_id)
            )
        """)


@router.post("/batches")
def submit_batch(
    batch: IngestionBatch,
    principal: AuthorizationContext = Depends(require_permission("ingestion_write")),
):
    received_at = datetime.now(timezone.utc).isoformat()
    accepted = 0
    quarantined = 0
    with connect() as connection:
        for ticket in batch.tickets:
            if ticket.status.lower() != "resolved":
                quarantined += 1
                INGESTION_RECORDS.labels("quarantined").inc()
                continue
            record_id = ticket.idempotency_key or str(uuid.uuid4())
            try:
                connection.execute(
                    """
                    INSERT INTO ingestion_records
                    (id, tenant_id, source, source_ticket_id, idempotency_key, status, payload, received_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record_id,
                        principal.tenant_id,
                        batch.source,
                        ticket.source_ticket_id,
                        ticket.idempotency_key,
                        ticket.status,
                        ticket.model_dump_json(),
                        received_at,
                    ),
                )
                accepted += 1
                INGESTION_RECORDS.labels("accepted").inc()
            except sqlite3.IntegrityError:
                INGESTION_RECORDS.labels("duplicate").inc()
    return {"batch_id": str(uuid.uuid4()), "accepted": accepted, "quarantined": quarantined}


@router.get("/batches")
def list_ingestion(
    principal: AuthorizationContext = Depends(require_permission("ingestion_read")),
):
    with connect() as connection:
        rows = connection.execute(
            "SELECT source, source_ticket_id, status, received_at FROM ingestion_records WHERE tenant_id = ? ORDER BY received_at DESC LIMIT 100",
            (principal.tenant_id,),
        ).fetchall()
    return {"records": [dict(row) for row in rows]}
