"""Contract test for ChangesRequested edit and resubmit (Quickstart Scenario related to US3)."""

from fastapi import status


class TestChangesRequestedEdit:
    """Contract test for quickstart Scenario: ChangesRequested → edit → resubmit → PendingReview."""

    def test_requester_can_edit_and_resubmit(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that a Requester can edit a ChangesRequested request and resubmit for review.

        FR-001, FR-006: After request-changes, requester edits and resubmits, status returns to PendingReview.
        """
        # Arrange: Create a Draft change request, submit, and request changes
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

        # Reviewer requests changes
        client.post(
            f"/api/v1/change-requests/{draft_id}/request-changes",
            headers=auth_headers_reviewer
        )

        # Act: Requester edits the change request
        edit_data = {
            "title": "Add user profile sidebar with enhanced styling",
            "description": "Add a sidebar with user profile information and enhanced styling to the dashboard",
            "reason_for_change": "Users need easier access to their profile settings with better UI"
        }

        response = client.put(
            f"/api/v1/change-requests/{draft_id}",
            json=edit_data,
            headers=auth_headers_requester
        )

        # Assert: Edit should succeed for ChangesRequested status
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "changes_requested"
        assert data["title"] == edit_data["title"]

        # Act: Requester resubmits for review
        response = client.post(
            f"/api/v1/change-requests/{draft_id}/resubmit",
            headers=auth_headers_requester
        )

        # Assert: Status should return to pending_review
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "pending_review"