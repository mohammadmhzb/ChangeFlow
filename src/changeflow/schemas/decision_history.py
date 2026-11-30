"""Pydantic models for DecisionHistory."""

from pydantic import BaseModel


class DecisionHistoryCreate(BaseModel):
    """Model for creating a decision history record."""
    change_request_id: str
    decision: str
    reviewer_id: str
    comments: str | None = None


class DecisionHistoryResponse(BaseModel):
    """Model for responding with decision history data."""
    id: str
    change_request_id: str
    decision: str
    reviewer_id: str
    timestamp: datetime
    comments: str | None = None
    
    class Config:
        from_attributes = True
