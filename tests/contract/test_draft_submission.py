"""Contract test for POST /api/v1/change-requests {id}/submit - Draft → PendingReview submission (Quickstart Scenario 2)."""

from fastapi import status


class TestDraftSubmission:
    """Contract test for quickstart Scenario 2: Successful submission from Draft to PendingReview."""

    def test_submit_draft_for_review(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that a Requester can submit a Draft change request for Reviewer evaluation.

        FR-001, FR-003: Creates Draft, transitions to PendingReview upon submission.
        Quickstart Scenario 2: Successful submission from Draft request.
        """
        # Arrange: Create a Draft change request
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

        # Act: Submit the draft for review
        response = client.post(
            f"/api/v1/change-requests/{draft_id}/submit",
            headers=auth_headers_requester
        )

        # Assert: Status should transition to pending_review
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "pending_review"
        assert data["version"] == 1