"""
Unit tests for WorkshopService class.

Tests the business logic layer for workshop management operations.
"""

import pytest
import os
import json
import tempfile
from app.services.workshop_service import WorkshopService
from app.stores.workshop_store import WorkshopStore
from app.validators.request_validator import RequestValidator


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
def workshop_store(temp_workshop_file):
    """Create a WorkshopStore instance with temporary file."""
    return WorkshopStore(temp_workshop_file)


@pytest.fixture
def validator():
    """Create a RequestValidator instance."""
    return RequestValidator()


@pytest.fixture
def workshop_service(workshop_store, validator):
    """Create a WorkshopService instance with dependencies."""
    return WorkshopService(workshop_store, validator)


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


class TestCreateWorkshop:
    """Tests for create_workshop method."""
    
    def test_create_workshop_success(self, workshop_service, valid_workshop_data):
        """Test successful workshop creation."""
        response, status_code = workshop_service.create_workshop(valid_workshop_data)
        
        assert status_code == 201
        assert response["success"] is True
        assert "data" in response
        assert "id" in response["data"]
        assert response["data"]["title"] == valid_workshop_data["title"]
        assert response["data"]["capacity"] == valid_workshop_data["capacity"]
    
    def test_create_workshop_missing_required_field(self, workshop_service):
        """Test workshop creation with missing required field."""
        invalid_data = {
            "description": "Missing title",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "online"
        }
        
        response, status_code = workshop_service.create_workshop(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "title" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_workshop_invalid_capacity(self, workshop_service, valid_workshop_data):
        """Test workshop creation with invalid capacity."""
        invalid_data = {**valid_workshop_data, "capacity": -5}
        
        response, status_code = workshop_service.create_workshop(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "capacity" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_workshop_invalid_delivery_mode(self, workshop_service, valid_workshop_data):
        """Test workshop creation with invalid delivery_mode."""
        invalid_data = {**valid_workshop_data, "delivery_mode": "invalid"}
        
        response, status_code = workshop_service.create_workshop(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "delivery_mode" in response["error"].lower()
        assert response["data"] == {}
    
    def test_create_workshop_invalid_date_format(self, workshop_service, valid_workshop_data):
        """Test workshop creation with invalid date format."""
        invalid_data = {**valid_workshop_data, "date": "15-03-2024"}
        
        response, status_code = workshop_service.create_workshop(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}
    
    def test_create_workshop_title_too_long(self, workshop_service, valid_workshop_data):
        """Test workshop creation with title exceeding max length."""
        invalid_data = {**valid_workshop_data, "title": "A" * 201}
        
        response, status_code = workshop_service.create_workshop(invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}


class TestGetWorkshop:
    """Tests for get_workshop method."""
    
    def test_get_workshop_success(self, workshop_service, valid_workshop_data):
        """Test successful workshop retrieval."""
        # Create a workshop first
        create_response, _ = workshop_service.create_workshop(valid_workshop_data)
        workshop_id = create_response["data"]["id"]
        
        # Retrieve the workshop
        response, status_code = workshop_service.get_workshop(workshop_id)
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"]["id"] == workshop_id
        assert response["data"]["title"] == valid_workshop_data["title"]
    
    def test_get_workshop_not_found(self, workshop_service):
        """Test retrieving non-existent workshop returns 404."""
        response, status_code = workshop_service.get_workshop("non-existent-id")
        
        assert status_code == 404
        assert response["success"] is False
        assert "error" in response
        assert "not found" in response["error"].lower()
        assert response["data"] == {}


class TestListWorkshops:
    """Tests for list_workshops method."""
    
    def test_list_workshops_empty(self, workshop_service):
        """Test listing workshops when none exist."""
        response, status_code = workshop_service.list_workshops()
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"] == []
    
    def test_list_workshops_multiple(self, workshop_service, valid_workshop_data):
        """Test listing multiple workshops."""
        # Create multiple workshops
        workshop_service.create_workshop(valid_workshop_data)
        workshop_service.create_workshop({**valid_workshop_data, "title": "Advanced Python"})
        
        response, status_code = workshop_service.list_workshops()
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
    
    def test_list_workshops_filter_by_start_date(self, workshop_service, valid_workshop_data):
        """Test filtering workshops by start_date."""
        # Create workshops with different dates
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-10"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-20"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-30"})
        
        response, status_code = workshop_service.list_workshops(start_date="2024-03-20")
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
        for workshop in response["data"]:
            assert workshop["date"] >= "2024-03-20"
    
    def test_list_workshops_filter_by_end_date(self, workshop_service, valid_workshop_data):
        """Test filtering workshops by end_date."""
        # Create workshops with different dates
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-10"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-20"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-30"})
        
        response, status_code = workshop_service.list_workshops(end_date="2024-03-20")
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
        for workshop in response["data"]:
            assert workshop["date"] <= "2024-03-20"
    
    def test_list_workshops_filter_by_date_range(self, workshop_service, valid_workshop_data):
        """Test filtering workshops by date range."""
        # Create workshops with different dates
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-10"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-20"})
        workshop_service.create_workshop({**valid_workshop_data, "date": "2024-03-30"})
        
        response, status_code = workshop_service.list_workshops(
            start_date="2024-03-15", 
            end_date="2024-03-25"
        )
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert response["data"][0]["date"] == "2024-03-20"
    
    def test_list_workshops_invalid_start_date_format(self, workshop_service):
        """Test listing with invalid start_date format returns 400."""
        response, status_code = workshop_service.list_workshops(start_date="15-03-2024")
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "start_date" in response["error"].lower()
        assert response["data"] == {}
    
    def test_list_workshops_invalid_end_date_format(self, workshop_service):
        """Test listing with invalid end_date format returns 400."""
        response, status_code = workshop_service.list_workshops(end_date="invalid")
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert "end_date" in response["error"].lower()
        assert response["data"] == {}
    
    def test_list_workshops_search_by_title(self, workshop_service, valid_workshop_data):
        """Test searching workshops by title keyword."""
        # Create workshops with different titles and descriptions
        workshop_service.create_workshop({
            **valid_workshop_data, 
            "title": "Python Basics",
            "description": "Introduction to programming"
        })
        workshop_service.create_workshop({
            **valid_workshop_data, 
            "title": "Java Advanced",
            "description": "Advanced Java concepts"
        })
        workshop_service.create_workshop({
            **valid_workshop_data, 
            "title": "Python Web Development",
            "description": "Build web applications"
        })
        
        response, status_code = workshop_service.list_workshops(search="Python")
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 2
        for workshop in response["data"]:
            assert "python" in workshop["title"].lower()
    
    def test_list_workshops_search_by_description(self, workshop_service, valid_workshop_data):
        """Test searching workshops by description keyword."""
        # Create workshops with different descriptions
        workshop_service.create_workshop({
            **valid_workshop_data, 
            "title": "Workshop A",
            "description": "Learn about databases"
        })
        workshop_service.create_workshop({
            **valid_workshop_data, 
            "title": "Workshop B",
            "description": "Learn about web development"
        })
        
        response, status_code = workshop_service.list_workshops(search="databases")
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
        assert "databases" in response["data"][0]["description"].lower()
    
    def test_list_workshops_search_case_insensitive(self, workshop_service, valid_workshop_data):
        """Test that search is case-insensitive."""
        workshop_service.create_workshop({**valid_workshop_data, "title": "Python Basics"})
        
        response, status_code = workshop_service.list_workshops(search="PYTHON")
        
        assert status_code == 200
        assert response["success"] is True
        assert len(response["data"]) == 1
    
    def test_list_workshops_search_no_matches(self, workshop_service, valid_workshop_data):
        """Test searching with no matches returns empty array."""
        workshop_service.create_workshop(valid_workshop_data)
        
        response, status_code = workshop_service.list_workshops(search="nonexistent")
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"] == []


class TestUpdateWorkshop:
    """Tests for update_workshop method."""
    
    def test_update_workshop_success(self, workshop_service, valid_workshop_data):
        """Test successful workshop update."""
        # Create a workshop first
        create_response, _ = workshop_service.create_workshop(valid_workshop_data)
        workshop_id = create_response["data"]["id"]
        
        # Update the workshop
        updated_data = {**valid_workshop_data, "title": "Updated Title"}
        response, status_code = workshop_service.update_workshop(workshop_id, updated_data)
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"]["id"] == workshop_id
        assert response["data"]["title"] == "Updated Title"
    
    def test_update_workshop_not_found(self, workshop_service, valid_workshop_data):
        """Test updating non-existent workshop returns 404."""
        response, status_code = workshop_service.update_workshop("non-existent-id", valid_workshop_data)
        
        assert status_code == 404
        assert response["success"] is False
        assert "error" in response
        assert "not found" in response["error"].lower()
        assert response["data"] == {}
    
    def test_update_workshop_invalid_data(self, workshop_service, valid_workshop_data):
        """Test updating workshop with invalid data returns 400."""
        # Create a workshop first
        create_response, _ = workshop_service.create_workshop(valid_workshop_data)
        workshop_id = create_response["data"]["id"]
        
        # Try to update with invalid data
        invalid_data = {**valid_workshop_data, "capacity": -10}
        response, status_code = workshop_service.update_workshop(workshop_id, invalid_data)
        
        assert status_code == 400
        assert response["success"] is False
        assert "error" in response
        assert response["data"] == {}


class TestDeleteWorkshop:
    """Tests for delete_workshop method."""
    
    def test_delete_workshop_success(self, workshop_service, valid_workshop_data):
        """Test successful workshop deletion."""
        # Create a workshop first
        create_response, _ = workshop_service.create_workshop(valid_workshop_data)
        workshop_id = create_response["data"]["id"]
        
        # Delete the workshop
        response, status_code = workshop_service.delete_workshop(workshop_id)
        
        assert status_code == 200
        assert response["success"] is True
        assert response["data"] == {}
        
        # Verify workshop is deleted
        get_response, get_status = workshop_service.get_workshop(workshop_id)
        assert get_status == 404
    
    def test_delete_workshop_not_found(self, workshop_service):
        """Test deleting non-existent workshop returns 404."""
        response, status_code = workshop_service.delete_workshop("non-existent-id")
        
        assert status_code == 404
        assert response["success"] is False
        assert "error" in response
        assert "not found" in response["error"].lower()
        assert response["data"] == {}
