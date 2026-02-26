"""
Unit tests for ChallengeService class.

Tests the business logic layer for challenge management operations.
"""

import pytest
import os
import json
import tempfile
from app.services.challenge_service import ChallengeService
from app.stores.challenge_store import ChallengeStore
from app.stores.workshop_store import WorkshopStore
from app.validators.request_validator import RequestValidator


@pytest.fixture
def temp_challenge_file():
    """Create a temporary file for challenge storage."""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    # Initialize with empty array
    with open(path, 'w') as f:
        json.dump([], f)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def temp_workshop_file():
    """Create a temporary file for workshop storage."""
    fd, path = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    # Initialize with empty array
    with open(path, 'w') as f:
        json.dump([], f)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def challenge_store(temp_challenge_file):
    """Create a ChallengeStore instance with temporary file."""
    return ChallengeStore(temp_challenge_file)


@pytest.fixture
def workshop_store(temp_workshop_file):
    """Create a WorkshopStore instance with temporary file."""
    return WorkshopStore(temp_workshop_file)


@pytest.fixture
def validator():
    """Create a RequestValidator instance."""
    return RequestValidator()


@pytest.fixture
def challenge_service(challenge_store, workshop_store, validator):
    """Create a ChallengeService instance with dependencies."""
    return ChallengeService(challenge_store, workshop_store, validator)


@pytest.fixture
def valid_workshop_data():
    """Provide valid workshop data for testing."""
    return {
        "title": "Python Basics",
        "description": "Learn Python fundamentals",
        "date": "2024-03-15",
        "time": "14:00",
        "duration": 120,
        "location": "Room 101",
        "capacity": 30,
        "instructor": "Jane Doe",
        "delivery_mode": "hybrid"
    }


@pytest.fixture
def valid_challenge_data():
    """Provide valid challenge data for testing."""
    return {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }


@pytest.fixture
def valid_participant_challenge_data():
    """Provide valid participant challenge data for testing."""
    return {
        "title": "My Custom Challenge",
        "description": "A challenge created by a participant",
        "participant_id": "participant@example.com"
    }


class TestCreateOrganizerChallenge:
    """Tests for create_organizer_challenge method."""
    
    def test_create_organizer_challenge_success(self, challenge_service, workshop_store, 
                                                valid_workshop_data, valid_challenge_data):
        """Test successful organizer challenge creation."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create challenge for the workshop
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert "data" in response
        assert "id" in response["data"]
        assert response["data"]["title"] == valid_challenge_data["title"]
        assert response["data"]["description"] == valid_challenge_data["description"]
        assert response["data"]["workshop_id"] == workshop_id
        assert response["data"]["created_by"] == "organizer"
    
    def test_create_organizer_challenge_workshop_not_found(self, challenge_service, 
                                                          valid_challenge_data):
        """Test creating challenge for non-existent workshop returns 404."""
        response, status_code = challenge_service.create_organizer_challenge(
            "non-existent-id", valid_challenge_data
        )
        
        assert status_code == 404
        assert response["success"] is False
        assert "error" in response
        assert "not found" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_organizer_challenge_missing_title(self, challenge_service, workshop_store,
                                                     valid_workshop_data):
        """Test creating challenge with missing title returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create challenge without title
        invalid_data = {"description": "Missing title"}
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "title" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_organizer_challenge_missing_description(self, challenge_service, workshop_store,
                                                           valid_workshop_data):
        """Test creating challenge with missing description returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create challenge without description
        invalid_data = {"title": "Missing description"}
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "description" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_organizer_challenge_empty_title(self, challenge_service, workshop_store,
                                                   valid_workshop_data):
        """Test creating challenge with empty title returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create challenge with empty title
        invalid_data = {"title": "", "description": "Valid description"}
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}


class TestCreateParticipantChallenge:
    """Tests for create_participant_challenge method."""
    
    def test_create_participant_challenge_success(self, challenge_service, 
                                                  valid_participant_challenge_data):
        """Test successful participant challenge creation."""
        response, status_code = challenge_service.create_participant_challenge(
            valid_participant_challenge_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert "data" in response
        assert "id" in response["data"]
        assert response["data"]["title"] == valid_participant_challenge_data["title"]
        assert response["data"]["description"] == valid_participant_challenge_data["description"]
        assert response["data"]["participant_id"] == valid_participant_challenge_data["participant_id"]
        assert response["data"]["created_by"] == "participant"
    
    def test_create_participant_challenge_duplicate_returns_403(self, challenge_service,
                                                               valid_participant_challenge_data):
        """Test that participant cannot create more than one challenge."""
        # Create first challenge
        response1, status_code1 = challenge_service.create_participant_challenge(
            valid_participant_challenge_data
        )
        
        assert status_code1 == 201
        assert response1["success"] is True
        
        # Try to create second challenge with same participant_id
        response2, status_code2 = challenge_service.create_participant_challenge(
            valid_participant_challenge_data
        )
        
        assert status_code2 == 403
        assert response2["success"] is False
        assert "error" in response2
        assert "already created" in response2["error"].lower()
        assert response2["data"] == {}
    
    def test_create_participant_challenge_missing_participant_id(self, challenge_service):
        """Test creating participant challenge without participant_id returns 400."""
        invalid_data = {
            "title": "My Challenge",
            "description": "Missing participant_id"
        }
        
        response, status_code = challenge_service.create_participant_challenge(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "participant_id" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_participant_challenge_missing_title(self, challenge_service):
        """Test creating participant challenge without title returns 400."""
        invalid_data = {
            "description": "Missing title",
            "participant_id": "participant@example.com"
        }
        
        response, status_code = challenge_service.create_participant_challenge(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "title" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_participant_challenge_missing_description(self, challenge_service):
        """Test creating participant challenge without description returns 400."""
        invalid_data = {
            "title": "My Challenge",
            "participant_id": "participant@example.com"
        }
        
        response, status_code = challenge_service.create_participant_challenge(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "description" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_participant_challenge_different_participants(self, challenge_service):
        """Test that different participants can each create one challenge."""
        # First participant creates a challenge
        data1 = {
            "title": "Challenge 1",
            "description": "First participant's challenge",
            "participant_id": "participant1@example.com"
        }
        response1, status_code1 = challenge_service.create_participant_challenge(data1)
        
        assert status_code1 == 201
        assert response1["success"] is True
        
        # Second participant creates a challenge
        data2 = {
            "title": "Challenge 2",
            "description": "Second participant's challenge",
            "participant_id": "participant2@example.com"
        }
        response2, status_code2 = challenge_service.create_participant_challenge(data2)
        
        assert status_code2 == 201
        assert response2["success"] is True
        
        # Verify both challenges have different IDs
        assert response1["data"]["id"] != response2["data"]["id"]
    
    def test_create_participant_challenge_empty_participant_id(self, challenge_service):
        """Test creating participant challenge with empty participant_id returns 400."""
        invalid_data = {
            "title": "My Challenge",
            "description": "Valid description",
            "participant_id": ""
        }
        
        response, status_code = challenge_service.create_participant_challenge(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}


class TestChallengeServiceIntegration:
    """Integration tests for ChallengeService."""
    
    def test_organizer_and_participant_challenges_coexist(self, challenge_service, workshop_store,
                                                         valid_workshop_data, valid_challenge_data,
                                                         valid_participant_challenge_data):
        """Test that organizer and participant challenges can coexist."""
        # Create a workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create organizer challenge
        org_response, org_status = challenge_service.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        assert org_status == 201
        
        # Create participant challenge
        part_response, part_status = challenge_service.create_participant_challenge(
            valid_participant_challenge_data
        )
        assert part_status == 201
        
        # Verify both challenges have unique IDs
        assert org_response["data"]["id"] != part_response["data"]["id"]
        
        # Verify organizer challenge has workshop_id
        assert org_response["data"]["workshop_id"] == workshop_id
        
        # Verify participant challenge has participant_id
        assert part_response["data"]["participant_id"] == valid_participant_challenge_data["participant_id"]


    def test_create_challenge_with_html_content(self, challenge_service, workshop_store,
                                                valid_workshop_data):
        """Test creating challenge with html_content field."""
        # Create a workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create challenge with html_content
        challenge_data = {
            "title": "HTML Challenge",
            "description": "A challenge with HTML content",
            "html_content": "<h2>Challenge Details</h2><p>Build a calculator with basic operations.</p>"
        }
        
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, challenge_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert response["data"]["html_content"] == challenge_data["html_content"]
    
    def test_create_challenge_with_empty_html_content(self, challenge_service, workshop_store,
                                                      valid_workshop_data):
        """Test creating challenge with empty html_content is allowed."""
        # Create a workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create challenge with empty html_content
        challenge_data = {
            "title": "Simple Challenge",
            "description": "A challenge without HTML content",
            "html_content": ""
        }
        
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, challenge_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert response["data"]["html_content"] == ""
    
    def test_create_challenge_without_html_content_gets_default(self, challenge_service, 
                                                                workshop_store, valid_workshop_data):
        """Test creating challenge without html_content gets default empty string."""
        # Create a workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create challenge without html_content field
        challenge_data = {
            "title": "Basic Challenge",
            "description": "A challenge without html_content field"
        }
        
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, challenge_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        # Should get default empty string from store
        assert response["data"]["html_content"] == ""



class TestListChallenges:
    """Tests for list_challenges method with access control."""
    
    @pytest.fixture
    def temp_registration_file(self):
        """Create a temporary file for registration storage."""
        fd, path = tempfile.mkstemp(suffix='.json')
        os.close(fd)
        # Initialize with empty array
        with open(path, 'w') as f:
            json.dump([], f)
        yield path
        # Cleanup
        if os.path.exists(path):
            os.remove(path)
    
    @pytest.fixture
    def registration_store(self, temp_registration_file):
        """Create a RegistrationStore instance with temporary file."""
        from app.stores.registration_store import RegistrationStore
        return RegistrationStore(temp_registration_file)
    
    @pytest.fixture
    def challenge_service_with_registration(self, challenge_store, workshop_store, 
                                           validator, registration_store):
        """Create a ChallengeService instance with registration store."""
        return ChallengeService(challenge_store, workshop_store, validator, registration_store)
    
    def test_list_challenges_workshop_not_found(self, challenge_service_with_registration):
        """Test listing challenges for non-existent workshop returns 404."""
        response, status_code = challenge_service_with_registration.list_challenges(
            "non-existent-id", "organizer"
        )
        
        assert status_code == 404
        assert response["success"] is False
        assert "not found" in response["error"].lower()
        assert response["data"] == {}
    
    def test_list_challenges_organizer_pending_status(self, challenge_service_with_registration,
                                                     workshop_store, valid_workshop_data,
                                                     valid_challenge_data):
        """Test organizer can view challenges during pending status."""
        # Create workshop with pending status (default)
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # List challenges as organizer
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "organizer"
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert response["data"][0]["title"] == valid_challenge_data["title"]
    
    def test_list_challenges_participant_pending_status(self, challenge_service_with_registration,
                                                       workshop_store, valid_workshop_data,
                                                       valid_challenge_data):
        """Test participant cannot view challenges during pending status."""
        # Create workshop with pending status (default)
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # Try to list challenges as participant
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "participant", "participant@example.com"
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert "not available during pending status" in response["error"]
        assert response["data"] == {}
    
    def test_list_challenges_registered_participant_ongoing_status(self, 
                                                                   challenge_service_with_registration,
                                                                   workshop_store, registration_store,
                                                                   valid_workshop_data,
                                                                   valid_challenge_data):
        """Test registered participant can view challenges during ongoing status."""
        # Create workshop with ongoing status
        workshop_data = {**valid_workshop_data, "status": "ongoing"}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Register a participant
        participant_email = "participant@example.com"
        registration_store.create({
            "workshop_id": workshop_id,
            "participant_name": "Test Participant",
            "participant_email": participant_email
        })
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # List challenges as registered participant
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "participant", participant_email
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert response["data"][0]["title"] == valid_challenge_data["title"]
    
    def test_list_challenges_unregistered_participant_ongoing_status(self,
                                                                    challenge_service_with_registration,
                                                                    workshop_store,
                                                                    valid_workshop_data,
                                                                    valid_challenge_data):
        """Test unregistered participant cannot view challenges during ongoing status."""
        # Create workshop with ongoing status
        workshop_data = {**valid_workshop_data, "status": "ongoing"}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # Try to list challenges as unregistered participant
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "participant", "unregistered@example.com"
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert "Only registered participants can view challenges" in response["error"]
        assert response["data"] == {}
    
    def test_list_challenges_participant_completed_status(self, challenge_service_with_registration,
                                                         workshop_store, valid_workshop_data,
                                                         valid_challenge_data):
        """Test participant cannot view challenges during completed status."""
        # Create workshop with completed status
        workshop_data = {**valid_workshop_data, "status": "completed"}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # Try to list challenges as participant
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "participant", "participant@example.com"
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert "Workshop has ended" in response["error"]
        assert response["data"] == {}
    
    def test_list_challenges_organizer_completed_status(self, challenge_service_with_registration,
                                                       workshop_store, valid_workshop_data,
                                                       valid_challenge_data):
        """Test organizer can view challenges during completed status."""
        # Create workshop with completed status
        workshop_data = {**valid_workshop_data, "status": "completed"}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # List challenges as organizer
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "organizer"
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert response["data"][0]["title"] == valid_challenge_data["title"]
    
    def test_list_challenges_empty_list(self, challenge_service_with_registration,
                                       workshop_store, valid_workshop_data):
        """Test listing challenges returns empty list when no challenges exist."""
        # Create workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # List challenges as organizer (no challenges created)
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "organizer"
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"] == []
    
    def test_list_challenges_multiple_challenges(self, challenge_service_with_registration,
                                                workshop_store, valid_workshop_data):
        """Test listing multiple challenges for a workshop."""
        # Create workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create multiple challenges
        challenge1 = {"title": "Challenge 1", "description": "First challenge"}
        challenge2 = {"title": "Challenge 2", "description": "Second challenge"}
        
        challenge_service_with_registration.create_organizer_challenge(workshop_id, challenge1)
        challenge_service_with_registration.create_organizer_challenge(workshop_id, challenge2)
        
        # List challenges as organizer
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "organizer"
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
        assert response["data"][0]["title"] == "Challenge 1"
        assert response["data"][1]["title"] == "Challenge 2"
    
    def test_list_challenges_no_email_provided_ongoing(self, challenge_service_with_registration,
                                                      workshop_store, valid_workshop_data,
                                                      valid_challenge_data):
        """Test participant without email cannot view challenges during ongoing status."""
        # Create workshop with ongoing status
        workshop_data = {**valid_workshop_data, "status": "ongoing"}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create a challenge
        challenge_service_with_registration.create_organizer_challenge(
            workshop_id, valid_challenge_data
        )
        
        # Try to list challenges as participant without email
        response, status_code = challenge_service_with_registration.list_challenges(
            workshop_id, "participant", None
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert "Only registered participants can view challenges" in response["error"]
        assert response["data"] == {}
