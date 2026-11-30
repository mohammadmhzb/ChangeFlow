"""SQLAlchemy model for ChangeRequest."""

import uuid

from sqlalchemy import Column, DateTime, Integer, String, Text, func

from changeflow.core.database import Base


class ChangeRequestStatus:
    """Status values for change request."""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    CHANGES_REQUESTED = "changes_requested"


class ChangeRequest(Base):
    """SQLAlchemy model for ChangeRequest."""

    __tablename__ = "change_requests"

    id = Column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    reason_for_change = Column(Text, nullable=False)
    requester_id = Column(String, nullable=False)
    status = Column(String, nullable=False, default="draft")
    version = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
