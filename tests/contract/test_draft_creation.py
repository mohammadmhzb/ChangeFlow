"""Contract test for POST /api/v1/change-requests - Draft creation."""

from fastapi import status


class TestDraftCreation:
    """Contract test for quickstart Scenario 1: Successful creation of a Draft request."""

    def test_create_draft_change_request(self, client, auth_headers_requester):
        """Test that a Requester can create a Draft change request with all required fields.

        FR-003, FR-001: Title max 255 chars, required fields (description, reason_for_change),
        default status Draft, version 1.
        """
        # Arrange
        change_request_data = {
            "title": "Add user profile sidebar",
            "description": "Add a sidebar with user profile information to the dashboard",
            "reason_for_change": "Users need easier access to their profile settings"
        }

        # Act
        response = client.post(
            "/api/v1/change-requests",
            json=change_request_data,
            headers=auth_headers_requester
        )

        # Assert
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == change_request_data["title"]
        assert data["description"] == change_request_data["description"]
        assert data["reason_for_change"] == change_request_data["reason_for_change"]
        assert data["status"] == "draft"
        assert data["version"] == 1
        assert "id" in data
        assert "created_at" in data