"""Contract test for self-approval prohibition (Quickstart Scenario 3; FR-007, FR-008)."""

from fastapi import status


class TestSelfApprovalProhibition:
    """Contract test for quickstart Scenario 3: Rejection of self-approval."""

    def test_requester_cannot_approve_own_request(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that a Requester cannot approve their own change request, even with Reviewer role.

        FR-007, FR-008: Self-approval is prohibited.
        Quickstart Scenario 3: Rejection of self-approval, even when the requester has the Reviewer role.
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

        # Act: Attempt to approve own request as requester (who also has reviewer role implicitly)
        response = client.post(
            f"/api/v1/change-requests/{draft_id}/approve",
            headers=auth_headers_requester
        )

        # Assert: Self-approval should be forbidden
        assert response.status_code == status.HTTP_403_FORBIDDEN