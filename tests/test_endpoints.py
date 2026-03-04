import pytest


class TestActivitiesEndpoint:
    """Test GET /activities endpoint"""

    def test_get_activities_returns_200(self, client):
        """Verify activities endpoint returns 200"""
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200

    def test_get_activities_returns_dict(self, client):
        """Verify activities endpoint returns a dict"""
        # Act
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        assert isinstance(activities, dict)

    def test_get_activities_contains_required_keys(self, client):
        """Verify each activity has required keys"""
        # Arrange
        required_keys = {"description", "schedule", "max_participants", "participants"}
        
        # Act
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        assert len(activities) > 0, "Should have at least one activity"
        for activity_name, activity in activities.items():
            assert isinstance(activity_name, str)
            assert required_keys.issubset(activity.keys()), f"{activity_name} missing required keys"

    def test_get_activities_participants_is_list(self, client):
        """Verify participants field is a list"""
        # Act
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        for activity_name, activity in activities.items():
            assert isinstance(activity["participants"], list), \
                f"{activity_name} participants should be a list"


class TestSignupEndpoint:
    """Test POST /activities/{activity_name}/signup endpoint"""

    def test_signup_valid_activity(self, client):
        """Sign up a new participant to an activity"""
        # Arrange
        activity = "Chess Club"
        email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup?email={email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert "message" in response.json()
        assert email in response.json()["message"]

    def test_signup_adds_participant_to_list(self, client):
        """Verify signup adds participant to the activity's list"""
        # Arrange
        activity = "Art Studio"
        email = "teststudent1@mergington.edu"
        
        # Act
        client.post(f"/activities/{activity}/signup?email={email}")
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        assert email in activities[activity]["participants"]

    def test_signup_nonexistent_activity(self, client):
        """Signup to non-existent activity returns 404"""
        # Arrange
        activity = "Nonexistent Activity"
        email = "test@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup?email={email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_signup_duplicate_email(self, client):
        """Signing up with existing email returns 400"""
        # Arrange
        activity = "Chess Club"
        email = "michael@mergington.edu"  # Already in Chess Club
        
        # Act
        response = client.post(
            f"/activities/{activity}/signup?email={email}"
        )
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"].lower()

    def test_signup_multiple_activities(self, client):
        """Same student can sign up for multiple activities"""
        # Arrange
        email = "multiactivity@mergington.edu"
        activity1 = "Chess Club"
        activity2 = "Drama Club"
        
        # Act
        response1 = client.post(
            f"/activities/{activity1}/signup?email={email}"
        )
        response2 = client.post(
            f"/activities/{activity2}/signup?email={email}"
        )
        activities = client.get("/activities").json()
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        assert email in activities[activity1]["participants"]
        assert email in activities[activity2]["participants"]

    def test_signup_increments_participant_count(self, client):
        """Verify participant count increases after signup"""
        # Arrange
        activity = "Science Club"
        email = "counttest@mergington.edu"
        
        # Act
        activities_before = client.get("/activities").json()
        count_before = len(activities_before[activity]["participants"])
        
        client.post(f"/activities/{activity}/signup?email={email}")
        
        activities_after = client.get("/activities").json()
        count_after = len(activities_after[activity]["participants"])
        
        # Assert
        assert count_after == count_before + 1


class TestRemoveParticipantEndpoint:
    """Test DELETE /activities/{activity_name}/participants endpoint"""

    def test_remove_existing_participant(self, client):
        """Remove a participant successfully"""
        # Arrange
        activity = "Tennis Club"
        email = "removeme@mergington.edu"
        client.post(f"/activities/{activity}/signup?email={email}")
        
        # Act
        response = client.delete(
            f"/activities/{activity}/participants?email={email}"
        )
        
        # Assert
        assert response.status_code == 200
        assert "Removed" in response.json()["message"]

    def test_remove_participant_from_list(self, client):
        """Verify participant is removed from activity list"""
        # Arrange
        activity = "Science Club"
        email = "removetest@mergington.edu"
        client.post(f"/activities/{activity}/signup?email={email}")
        
        # Act
        client.delete(f"/activities/{activity}/participants?email={email}")
        activities = client.get("/activities").json()
        
        # Assert
        assert email not in activities[activity]["participants"]

    def test_remove_nonexistent_participant(self, client):
        """Removing non-existent participant returns 404"""
        # Arrange
        activity = "Chess Club"
        email = "notexist@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity}/participants?email={email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_remove_from_nonexistent_activity(self, client):
        """Removing from non-existent activity returns 404"""
        # Arrange
        activity = "Fake Activity"
        email = "someone@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity}/participants?email={email}"
        )
        
        # Assert
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_remove_multiple_times_fails(self, client):
        """Removing same participant twice fails on second attempt"""
        # Arrange
        activity = "Drama Club"
        email = "doubleremove@mergington.edu"
        client.post(f"/activities/{activity}/signup?email={email}")
        
        # Act
        response1 = client.delete(
            f"/activities/{activity}/participants?email={email}"
        )
        response2 = client.delete(
            f"/activities/{activity}/participants?email={email}"
        )
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 404

    def test_remove_decrements_participant_count(self, client):
        """Verify participant count decreases after removal"""
        # Arrange
        activity = "Programming Class"
        email = "decrement@mergington.edu"
        client.post(f"/activities/{activity}/signup?email={email}")
        
        # Act
        activities_before = client.get("/activities").json()
        count_before = len(activities_before[activity]["participants"])
        
        client.delete(f"/activities/{activity}/participants?email={email}")
        
        activities_after = client.get("/activities").json()
        count_after = len(activities_after[activity]["participants"])
        
        # Assert
        assert count_after == count_before - 1


class TestRootEndpoint:
    """Test GET / endpoint"""

    def test_root_redirects_to_static(self, client):
        """Root endpoint redirects to static index.html"""
        # Act
        response = client.get("/", follow_redirects=True)
        
        # Assert
        assert response.status_code == 200
        assert "DOCTYPE" in response.text or "html" in response.text.lower()
