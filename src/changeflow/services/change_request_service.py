"""Service layer for ChangeRequest operations."""

from changeflow.models.change_request import ChangeRequest
from changeflow.models.decision_history import DecisionHistory
from changeflow.models.enums import UserRole
from changeflow.models.user import User


def create_change_request(db, *, title: str, description: str, reason_for_change: str, requester_id: str):
    """Create a new change request."""
    # Validate requester exists and has REQUESTER role
    requester = db.query(User).filter(User.id == requester_id).first()
    if not requester:
        raise ValueError(f"Requester with id {requester_id} not found")
    if requester.role != UserRole.REQUESTER:
        raise ValueError(f"User {requester_id} is not a Requester")
    
    # Create the change request
    db_change_request = ChangeRequest(
        title=title,
        description=description,
        reason_for_change=reason_for_change,
        requester_id=requester_id,
        status="draft",
    )
    
    db.add(db_change_request)
    db.commit()
    db.refresh(db_change_request)
    
    return db_change_request


def get_change_request(db, change_request_id: str):
    """Get a change request by ID."""
    return db.query(ChangeRequest).filter(ChangeRequest.id == change_request_id).first()


def add_decision(db, *, change_request_id: str, decision: str, reviewer_id: str, comments: str | None = None):
    """Add a decision record for a change request."""
    if decision not in ["approved", "changes_requested"]:
        raise ValueError(f"Invalid decision: {decision}")
    
    db_decision = DecisionHistory(
        change_request_id=change_request_id,
        decision=decision,
        reviewer_id=reviewer_id,
        comments=comments,
    )
    
    db.add(db_decision)
    db.commit()
    db.refresh(db_decision)
    
    return db_decision
