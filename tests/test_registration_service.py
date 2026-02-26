"""
Unit tests for RegistrationService class.

Tests the business logic layer for registration management operations.
"""

import pytest
import os
import json
import tempfile
from app.services.registration_service import RegistrationService
from app.stores.registration_store import RegistrationStore
from app.stores.workshop_store import WorkshopStore
from app.validators.request_validator import RequestValidator


@pytest.fixture
def temp_registration_file():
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
def registration_store(temp_registration_file):
    """Create a RegistrationStore instance with temporary file."""
    return RegistrationStore(temp_registration_file)


@pytest.fixture
def workshop_store(temp_workshop_file):
    """Create a WorkshopStore instance with temporary file."""
    return WorkshopStore(temp_workshop_file)


@pytest.fixture
def validator():
    """Create a RequestValidator instance."""
    return RequestValidator()


@pytest.fixture
def registration_service(registration_store, workshop_store, validator):
    """Create a RegistrationService instance with dependencies."""
    return RegistrationService(registration_store, workshop_store, validator)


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
def valid_registration_data():
    """Provide valid registration data for testing."""
    return {
        "participant_name": "John Smith",
        "participant_email": "john@example.com"
    }


class TestCreateRegistration:
    """Tests for create_registration method."""
    
    def test_create_registration_success(self, registration_service, workshop_store,
                                        valid_workshop_data, valid_registration_data):
        """Test successful registration creation."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create registration
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert "data" in response
        assert "id" in response["data"]
        assert response["data"]["participant_name"] == valid_registration_data["participant_name"]
        assert response["data"]["participant_email"] == valid_registration_data["participant_email"]
        assert response["data"]["workshop_id"] == workshop_id
        assert "registered_at" in response["data"]
    
    def test_create_registration_workshop_not_found(self, registration_service,
                                                   valid_registration_data):
        """Test creating registration for non-existent workshop returns 404."""
        response, status_code = registration_service.create_registration(
            "non-existent-id", valid_registration_data
        )
        
        assert status_code == 404
        assert response["success"] is False
        assert "error" in response
        assert "not found" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_registration_missing_name(self, registration_service, workshop_store,
                                             valid_workshop_data):
        """Test creating registration with missing name returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create registration without name
        invalid_data = {"participant_email": "john@example.com"}
        response, status_code = registration_service.create_registration(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "participant_name" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_registration_missing_email(self, registration_service, workshop_store,
                                              valid_workshop_data):
        """Test creating registration with missing email returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create registration without email
        invalid_data = {"participant_name": "John Smith"}
        response, status_code = registration_service.create_registration(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "participant_email" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_registration_invalid_email(self, registration_service, workshop_store,
                                              valid_workshop_data):
        """Test creating registration with invalid email returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create registration with invalid email
        invalid_data = {
            "participant_name": "John Smith",
            "participant_email": "invalid-email"
        }
        response, status_code = registration_service.create_registration(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "email" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_registration_duplicate_returns_409(self, registration_service, workshop_store,
                                                      valid_workshop_data, valid_registration_data):
        """Test that duplicate registration returns 409."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create first registration
        response1, status_code1 = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code1 == 201
        assert response1["success"] is True
        
        # Try to create duplicate registration
        response2, status_code2 = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code2 == 409
        assert response2["success"] is False
        assert "error" in response2
        assert "already registered" in response2["error"].lower()
        assert response2["data"] == {}
    
    def test_create_registration_capacity_enforcement(self, registration_service, workshop_store,
                                                     valid_workshop_data):
        """Test that workshop capacity is enforced."""
        # Create a workshop with capacity of 2
        workshop_data = {**valid_workshop_data, "capacity": 2}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create first registration
        data1 = {
            "participant_name": "Participant 1",
            "participant_email": "participant1@example.com"
        }
        response1, status_code1 = registration_service.create_registration(workshop_id, data1)
        assert status_code1 == 201
        
        # Create second registration
        data2 = {
            "participant_name": "Participant 2",
            "participant_email": "participant2@example.com"
        }
        response2, status_code2 = registration_service.create_registration(workshop_id, data2)
        assert status_code2 == 201
        
        # Try to create third registration (should fail due to capacity)
        data3 = {
            "participant_name": "Participant 3",
            "participant_email": "participant3@example.com"
        }
        response3, status_code3 = registration_service.create_registration(workshop_id, data3)
        
        assert status_code3 == 409
        assert response3["success"] is False
        assert "error" in response3
        assert "capacity" in response3["error"].lower()
        assert response3["data"] == {}
    
    def test_create_registration_different_workshops(self, registration_service, workshop_store,
                                                    valid_workshop_data, valid_registration_data):
        """Test that same participant can register for different workshops."""
        # Create two workshops
        workshop1 = workshop_store.create(valid_workshop_data)
        workshop1_id = workshop1["id"]
        
        workshop2 = workshop_store.create({**valid_workshop_data, "title": "Advanced Python"})
        workshop2_id = workshop2["id"]
        
        # Register for first workshop
        response1, status_code1 = registration_service.create_registration(
            workshop1_id, valid_registration_data
        )
        assert status_code1 == 201
        
        # Register for second workshop (should succeed)
        response2, status_code2 = registration_service.create_registration(
            workshop2_id, valid_registration_data
        )
        assert status_code2 == 201
        
        # Verify both registrations have different IDs
        assert response1["data"]["id"] != response2["data"]["id"]
    
    def test_create_registration_empty_name(self, registration_service, workshop_store,
                                           valid_workshop_data):
        """Test creating registration with empty name returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create registration with empty name
        invalid_data = {
            "participant_name": "",
            "participant_email": "john@example.com"
        }
        response, status_code = registration_service.create_registration(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}
    
    def test_create_registration_empty_email(self, registration_service, workshop_store,
                                            valid_workshop_data):
        """Test creating registration with empty email returns 400."""
        # Create a workshop first
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Try to create registration with empty email
        invalid_data = {
            "participant_name": "John Smith",
            "participant_email": ""
        }
        response, status_code = registration_service.create_registration(
            workshop_id, invalid_data
        )
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}
    
    def test_create_registration_eligible_pending_and_enabled(self, registration_service, 
                                                              workshop_store, valid_workshop_data,
                                                              valid_registration_data):
        """Test registration succeeds when status is pending and signups are enabled."""
        # Create a workshop with status="pending" and signups_enabled=True
        workshop_data = {
            **valid_workshop_data,
            "status": "pending",
            "signups_enabled": True
        }
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create registration should succeed
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 201
        assert response["success"] is True
        assert "data" in response
        assert response["data"]["workshop_id"] == workshop_id
    
    def test_create_registration_rejected_wrong_status_ongoing(self, registration_service,
                                                               workshop_store, valid_workshop_data,
                                                               valid_registration_data):
        """Test registration is rejected when workshop status is ongoing."""
        # Create a workshop with status="ongoing"
        workshop_data = {
            **valid_workshop_data,
            "status": "ongoing",
            "signups_enabled": True
        }
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create registration should be rejected
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert response["error"] == "Workshop is not accepting registrations"
        assert response["data"] == {}
    
    def test_create_registration_rejected_wrong_status_completed(self, registration_service,
                                                                 workshop_store, valid_workshop_data,
                                                                 valid_registration_data):
        """Test registration is rejected when workshop status is completed."""
        # Create a workshop with status="completed"
        workshop_data = {
            **valid_workshop_data,
            "status": "completed",
            "signups_enabled": True
        }
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create registration should be rejected
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert response["error"] == "Workshop is not accepting registrations"
        assert response["data"] == {}
    
    def test_create_registration_rejected_signups_disabled(self, registration_service,
                                                          workshop_store, valid_workshop_data,
                                                          valid_registration_data):
        """Test registration is rejected when signups are disabled."""
        # Create a workshop with signups_enabled=False
        workshop_data = {
            **valid_workshop_data,
            "status": "pending",
            "signups_enabled": False
        }
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Create registration should be rejected
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 403
        assert response["success"] is False
        assert response["error"] == "Signups are currently disabled"
        assert response["data"] == {}
    
    def test_create_registration_capacity_check_after_eligibility(self, registration_service,
                                                                  workshop_store, valid_workshop_data,
                                                                  valid_registration_data):
        """Test that capacity checks still work for eligible registrations."""
        # Create a workshop with capacity 1, status="pending", signups_enabled=True
        workshop_data = {
            **valid_workshop_data,
            "capacity": 1,
            "status": "pending",
            "signups_enabled": True
        }
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # First registration should succeed
        response1, status_code1 = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        assert status_code1 == 201
        assert response1["success"] is True
        
        # Second registration should fail due to capacity
        second_registration_data = {
            "participant_name": "Jane Doe",
            "participant_email": "jane@example.com"
        }
        response2, status_code2 = registration_service.create_registration(
            workshop_id, second_registration_data
        )
        assert status_code2 == 409
        assert response2["success"] is False
        assert "capacity" in response2["error"].lower()


class TestListRegistrations:
    """Tests for list_registrations method."""
    
    def test_list_registrations_empty(self, registration_service):
        """Test listing registrations when none exist."""
        response, status_code = registration_service.list_registrations()
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"] == []
    
    def test_list_registrations_single(self, registration_service, workshop_store,
                                      valid_workshop_data, valid_registration_data):
        """Test listing single registration."""
        # Create a workshop and registration
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        registration_service.create_registration(workshop_id, valid_registration_data)
        
        # List registrations
        response, status_code = registration_service.list_registrations()
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert response["data"][0]["participant_name"] == valid_registration_data["participant_name"]
        assert response["data"][0]["participant_email"] == valid_registration_data["participant_email"]
        assert response["data"][0]["workshop_id"] == workshop_id
    
    def test_list_registrations_multiple(self, registration_service, workshop_store,
                                        valid_workshop_data):
        """Test listing multiple registrations."""
        # Create a workshop
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        # Create multiple registrations
        data1 = {
            "participant_name": "Participant 1",
            "participant_email": "participant1@example.com"
        }
        data2 = {
            "participant_name": "Participant 2",
            "participant_email": "participant2@example.com"
        }
        data3 = {
            "participant_name": "Participant 3",
            "participant_email": "participant3@example.com"
        }
        
        registration_service.create_registration(workshop_id, data1)
        registration_service.create_registration(workshop_id, data2)
        registration_service.create_registration(workshop_id, data3)
        
        # List registrations
        response, status_code = registration_service.list_registrations()
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 3
    
    def test_list_registrations_multiple_workshops(self, registration_service, workshop_store,
                                                  valid_workshop_data):
        """Test listing registrations across multiple workshops."""
        # Create two workshops
        workshop1 = workshop_store.create(valid_workshop_data)
        workshop1_id = workshop1["id"]
        
        workshop2 = workshop_store.create({**valid_workshop_data, "title": "Advanced Python"})
        workshop2_id = workshop2["id"]
        
        # Create registrations for both workshops
        data1 = {
            "participant_name": "Participant 1",
            "participant_email": "participant1@example.com"
        }
        data2 = {
            "participant_name": "Participant 2",
            "participant_email": "participant2@example.com"
        }
        
        registration_service.create_registration(workshop1_id, data1)
        registration_service.create_registration(workshop2_id, data2)
        
        # List all registrations
        response, status_code = registration_service.list_registrations()
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
        
        # Verify registrations have correct workshop IDs
        workshop_ids = [reg["workshop_id"] for reg in response["data"]]
        assert workshop1_id in workshop_ids
        assert workshop2_id in workshop_ids
    
    def test_list_registrations_includes_all_fields(self, registration_service, workshop_store,
                                                   valid_workshop_data, valid_registration_data):
        """Test that list_registrations includes all required fields."""
        # Create a workshop and registration
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        registration_service.create_registration(workshop_id, valid_registration_data)
        
        # List registrations
        response, status_code = registration_service.list_registrations()
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        
        registration = response["data"][0]
        assert "id" in registration
        assert "workshop_id" in registration
        assert "participant_name" in registration
        assert "participant_email" in registration
        assert "registered_at" in registration


class TestRegistrationServiceIntegration:
    """Integration tests for RegistrationService."""
    
    def test_registration_workflow(self, registration_service, workshop_store,
                                   valid_workshop_data):
        """Test complete registration workflow."""
        # Create a workshop with capacity of 2
        workshop_data = {**valid_workshop_data, "capacity": 2}
        workshop = workshop_store.create(workshop_data)
        workshop_id = workshop["id"]
        
        # Register first participant
        data1 = {
            "participant_name": "Alice",
            "participant_email": "alice@example.com"
        }
        response1, status1 = registration_service.create_registration(workshop_id, data1)
        assert status1 == 201
        
        # Register second participant
        data2 = {
            "participant_name": "Bob",
            "participant_email": "bob@example.com"
        }
        response2, status2 = registration_service.create_registration(workshop_id, data2)
        assert status2 == 201
        
        # List registrations
        list_response, list_status = registration_service.list_registrations()
        assert list_status == 200
        assert len(list_response["data"]) == 2
        
        # Try to register third participant (should fail)
        data3 = {
            "participant_name": "Charlie",
            "participant_email": "charlie@example.com"
        }
        response3, status3 = registration_service.create_registration(workshop_id, data3)
        assert status3 == 409
        
        # Try duplicate registration (should fail)
        response4, status4 = registration_service.create_registration(workshop_id, data1)
        assert status4 == 409
    
    def test_registration_timestamp_format(self, registration_service, workshop_store,
                                          valid_workshop_data, valid_registration_data):
        """Test that registration timestamp is in ISO 8601 format."""
        # Create a workshop and registration
        workshop = workshop_store.create(valid_workshop_data)
        workshop_id = workshop["id"]
        
        response, status_code = registration_service.create_registration(
            workshop_id, valid_registration_data
        )
        
        assert status_code == 201
        assert "registered_at" in response["data"]
        
        # Verify timestamp format (ISO 8601 with Z suffix)
        timestamp = response["data"]["registered_at"]
        assert isinstance(timestamp, str)
        assert timestamp.endswith("Z")
        assert "T" in timestamp
