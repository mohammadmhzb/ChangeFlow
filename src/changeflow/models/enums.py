"""Enumerations for ChangeFlow."""

from enum import Enum


class UserRole(str, Enum):
    """User roles in the system."""
    REQUESTER = "requester"
    REVIEWER = "reviewer"


class ChangeRequestStatus(str, Enum):
    """Status of a change request."""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    CHANGES_REQUESTED = "changes_requested"
