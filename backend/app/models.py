from typing import List, Optional

from pydantic import BaseModel, Field


class TicketQuery(BaseModel):
    subject: str = Field(
        min_length=1,
        max_length=200,
        description="Short summary of the support ticket.",
        examples=["Recent transactions missing after nightly sync"],
    )
    description: str = Field(
        min_length=1,
        max_length=4000,
        description="Detailed problem report.",
        examples=["The latest transactions are missing because source exports use local time while the sync window uses UTC."],
    )
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    k: int = Field(default=3, ge=1, le=10, description="Maximum number of matches to return.")


class Match(BaseModel):
    ticket_id: str
    category: str
    subject: str
    resolution_notes: str
    tags: List[str]
    created_at: str
    score: float
    reasons: List[str]


class SimilarTicketsResponse(BaseModel):
    status: str
    top_score: float
    threshold: float
    matches: List[Match]
    guidance: Optional[str] = None
