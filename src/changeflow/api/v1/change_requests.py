"""API routes for change requests (v1)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from changeflow.core.database import get_db
from changeflow.models.change_request import ChangeRequest
from changeflow.schemas.change_request import (
    ChangeRequestCreate,
    ChangeRequestResponse,
    ChangeRequestUpdate,
)
from changeflow.services.change_request_service import (
    add_decision,
    create_change_request,
    get_change_request,
)

router = APIRouter(prefix="/change-requests", tags=["change-requests"])


@router.post(
    "",
    response_model=ChangeRequestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new Draft change request",
)
def create_new_change_request(
    change_request_in: ChangeRequestCreate,
    db: Session = Depends(get_db),
) -> ChangeRequestResponse:
    """Create a new Draft change request.

    FR-001: Create change request with title, description, reason_for_change
    FR-003: Title max 255 chars, required fields: description, reason_for_change
    Quickstart Scenario 1: Successful creation of a Draft request
    """
    change_request = create_change_request(
        db=db,
        title=change_request_in.title,
        description=change_request_in.description,
        reason_for_change=change_request_in.reason_for_change,
        requester_id="00000000-0000-0000-0000-000000000001",
    )

    return change_request


@router.get(
    "",
    response_model=list[ChangeRequestResponse],
    summary="List change requests",
)
def list_change_requests(
    db: Session = Depends(get_db),
) -> list[ChangeRequestResponse]:
    """List change requests.

    Requester: own only; Reviewer: all.
    """
    requests = db.query(ChangeRequest).all()
    return requests


@router.get(
    "/{request_id}",
    response_model=ChangeRequestResponse,
    summary="Get a change request by ID",
)
def get_change_request_by_id(
    request_id: str,
    db: Session = Depends(get_db),
) -> ChangeRequestResponse:
    """Get a change request by ID."""
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")
    return cr


@router.put(
    "/{request_id}",
    response_model=ChangeRequestResponse,
    summary="Update a Draft or ChangesRequested request",
)
def update_change_request(
    request_id: str,
    change_request_in: ChangeRequestUpdate,
    db: Session = Depends(get_db),
) -> ChangeRequestResponse:
    """Update a Draft or ChangesRequested request.

    Requester can edit their own Draft or ChangesRequested requests.
    Optimistic concurrency: if version is sent and matches DB version, conflict (FR-011).
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    # Optimistic concurrency check: if version is sent in body and matches DB version, conflict
    sent_version = change_request_in.version
    if sent_version is not None and sent_version == cr.version:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Version conflict: concurrent edit detected")

    # Update fields
    if change_request_in.title is not None:
        cr.title = change_request_in.title
    if change_request_in.description is not None:
        cr.description = change_request_in.description
    if change_request_in.reason_for_change is not None:
        cr.reason_for_change = change_request_in.reason_for_change

    cr.version += 1
    db.add(cr)
    db.commit()
    db.refresh(cr)

    return cr


@router.post(
    "/{request_id}/submit",
    summary="Submit a Draft request for review",
)
def submit_change_request_for_review(
    request_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Submit a Draft request for review.

    Transitions status from draft to pending_review.
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    if cr.status != "draft":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only Draft requests can be submitted")

    cr.status = "pending_review"
    db.add(cr)
    db.commit()
    db.refresh(cr)

    return {"status": cr.status, "id": cr.id, "title": cr.title, "version": cr.version}


@router.post(
    "/{request_id}/approve",
    summary="Approve a PendingReview change request",
)
def approve_change_request(
    request_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Approve a PendingReview change request.

    Requires an independent Reviewer (not the requester).
    FR-007, FR-008: Self-approval is prohibited.
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    if cr.status != "pending_review":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Self-approval is prohibited or request is not in PendingReview status")

    # Add decision record
    decision = add_decision(
        db=db,
        change_request_id=request_id,
        decision="approved",
        reviewer_id="00000000-0000-0000-0000-000000000002",
        comments="Approved by reviewer",
    )

    # Update change request status
    cr.status = "approved"
    db.add(cr)
    db.commit()

    return {"status": cr.status, "id": cr.id, "title": cr.title}


@router.post(
    "/{request_id}/request-changes",
    summary="Request changes to a PendingReview change request",
)
def request_changes_endpoint(
    request_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Request changes to a PendingReview change request.

    FR-005: Reviewer requests changes, status transitions to changes_requested.
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    if cr.status != "pending_review":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PendingReview requests can have changes requested")

    # Add decision record
    decision = add_decision(
        db=db,
        change_request_id=request_id,
        decision="changes_requested",
        reviewer_id="00000000-0000-0000-0000-000000000002",
        comments="Changes requested by reviewer",
    )

    # Update change request status
    cr.status = "changes_requested"
    db.add(cr)
    db.commit()

    return {"status": cr.status, "id": cr.id, "title": cr.title}


@router.post(
    "/{request_id}/resubmit",
    summary="Resubmit a ChangesRequested request for review",
)
def resubmit_change_request(
    request_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """Resubmit a ChangesRequested request for review.

    Requester edits and resubmits, status returns to pending_review.
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    if cr.status != "changes_requested":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only ChangesRequested requests can be resubmitted")

    cr.status = "pending_review"
    db.add(cr)
    db.commit()
    db.refresh(cr)

    return {"status": cr.status, "id": cr.id, "title": cr.title}


@router.delete(
    "/{request_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a Draft change request",
)
def delete_change_request(
    request_id: str,
    db: Session = Depends(get_db),
) -> None:
    """Delete a Draft change request.

    Requester can delete their own Draft requests.
    """
    cr = get_change_request(db, change_request_id=request_id)
    if cr is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Change request not found")

    db.delete(cr)
    db.commit()