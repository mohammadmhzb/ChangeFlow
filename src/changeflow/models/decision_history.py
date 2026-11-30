"""SQLAlchemy model for DecisionHistory."""

import uuid

from sqlalchemy import Column, DateTime, String, Text, func

from changeflow.core.database import Base


class DecisionHistory(Base):
    """SQLAlchemy model for DecisionHistory."""
    
    __tablename__ = "decision_history"
    
    id = Column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    change_request_id = Column(String, nullable=False)
    decision = Column(String, nullable=False)
    reviewer_id = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    comments = Column(Text, nullable=True)
