"""Contract test for approval and request-changes workflow (Quickstart Scenarios 4-5)."""

from fastapi import status


class TestApprovalWorkflow:
    """Contract test for quickstart Scenarios 4-5: Approval and request-changes workflow."""

    def test_independent_reviewer_can_approve(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that an independent Reviewer can approve a PendingReview change request.

        FR-001, FR-004: Independent Reviewer approval transitions status to approved.
        Quickstart Scenario 4: Successful approval by independent Reviewer.
        """
        # Arrange: Create a Draft change request and submit for review
        create_data = {
            "title": "Add user profile sidebar",
            "description": "Add a sidebar with user profile information to the dashboard",
            "reason_for_change": "Users need easier access to their profile settings"
        }

        response = client.post(
            "/api/v1/change-requests",
            json=create_data,
            headers=auth_headers_requester
        )
        assert response.status_code == status.HTTP_201_CREATED
        draft_id = response.json()["id"]

        # Submit for review
        client.post(
            f"/api/v1/change-requests/{draft_id}/submit",
            headers=auth_headers_requester
        )

        # Act: Reviewer approves
        response = client.post(
            f"/api/v1/change-requests/{draft_id}/approve",
            headers=auth_headers_reviewer
        )

        # Assert: Status should be approved
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "approved"

    def test_reviewer_can_request_changes(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that a Reviewer can request changes to a PendingReview change request.

        FR-001, FR-005: Reviewer requests changes, status transitions to changes_requested.
        Quickstart Scenario 5: Rejection of editing an Approved request (the request-changes path).
        """
        # Arrange: Create a Draft change request and submit for review
        create_data = {
            "title": "Add user profile sidebar",
            "description": "Add a sidebar with user profile information to the dashboard",
            "reason_for_change": "Users need easier access to their profile settings"
        }

        response = client.post(
            "/api/v1/change-requests",
            json=create_data,
            headers=auth_headers_requester
        )
        assert response.status_code == status.HTTP_201_CREATED
        draft_id = response.json()["id"]

        # Submit for review
        client.post(
            f"/api/v1/change-requests/{draft_id}/submit",
            headers=auth_headers_requester
        )

        # Act: Reviewer requests changes
        response = client.post(
            f"/api/v1/change-requests/{draft_id}/request-changes",
            headers=auth_headers_reviewer
        )

        # Assert: Status should be changes_requested
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "changes_requested"