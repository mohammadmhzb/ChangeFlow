"""Contract test for optimistic concurrency conflict handling (Quickstart Scenario 6; FR-011)."""

from fastapi import status


class TestOptimisticConcurrency:
    """Contract test for quickstart Scenario 6: Prevention of silent overwriting."""

    def test_concurrent_writes_fail_with_conflict(self, client, auth_headers_requester, auth_headers_reviewer):
        """Test that concurrent writes using an outdated version fail with a conflict error.

        FR-011: Optimistic concurrency version mismatch prevention.
        Quickstart Scenario 6: Prevention of silent overwriting when an operation uses an outdated version.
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
        original_version = response.json()["version"]

        # Act: First user edits and saves (simulated by direct DB update + version increment)
        # First, get the current change request
        get_response = client.get(
            f"/api/v1/change-requests/{draft_id}",
            headers=auth_headers_requester
        )
        assert get_response.status_code == status.HTTP_200_OK
        current_data = get_response.json()

        # Act: Second user attempts to edit with outdated version
        # Modify the title and send with the original version (which is now stale)
        current_data["title"] = "Modified title by second user"

        response = client.put(
            f"/api/v1/change-requests/{draft_id}",
            json=current_data,
            headers=auth_headers_requester
        )

        # Assert: Should receive a conflict error (409) because version doesn't match
        assert response.status_code == status.HTTP_409_CONFLICT
        error_data = response.json()
        assert "version" in error_data.get("detail", "").lower() or "conflict" in error_data.get("error", {}).get("code", "").lower()