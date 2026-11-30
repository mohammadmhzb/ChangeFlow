"""Pydantic models for ChangeRequest."""

from datetime import datetime

from pydantic import BaseModel, Field

from changeflow.models.enums import ChangeRequestStatus


class ChangeRequestBase(BaseModel):
    """Base model for ChangeRequest."""
    title: str = Field(max_length=255, description="Title max 255 characters")
    description: str = Field(..., description="Description of the change")
    reason_for_change: str = Field(..., description="Reason for the change")


class ChangeRequestCreate(ChangeRequestBase):
    """Model for creating a new change request."""


class ChangeRequestUpdate(BaseModel):
    """Model for updating a change request."""
    title: str | None = Field(default=None, max_length=255, description="Title max 255 characters")
    description: str | None = Field(default=None, description="Description of the change")
    reason_for_change: str | None = Field(default=None, description="Reason for the change")
    version: int | None = Field(default=None, description="Version for optimistic concurrency check")


class ChangeRequestResponse(BaseModel):
    """Model for responding with change request data."""
    id: str
    title: str
    description: str
    reason_for_change: str
    requester_id: str
    status: ChangeRequestStatus
    version: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
