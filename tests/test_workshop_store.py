"""
Unit tests for WorkshopStore class
"""

import json
import os
import pytest
from app.stores.workshop_store import WorkshopStore


@pytest.fixture
def temp_store(tmp_path):
    """Create a temporary WorkshopStore for testing"""
    file_path = tmp_path / "test_workshops.json"
    store = WorkshopStore(str(file_path))
    yield store
    # Cleanup
    if os.path.exists(file_path):
        os.remove(file_path)


def test_file_initialization_creates_empty_array(tmp_path):
    """Test that file initialization creates an empty JSON array"""
    file_path = tmp_path / "workshops.json"
    store = WorkshopStore(str(file_path))
    
    assert os.path.exists(file_path)
    with open(file_path, 'r') as f:
        data = json.load(f)
    assert data == []


def test_create_generates_unique_id(temp_store):
    """Test that create() generates a unique ID for the workshop"""
    workshop_data = {
        "title": "Python Basics",
        "description": "Learn Python",
        "date": "2024-03-15",
        "time": "14:00",
        "duration": 120,
        "location": "Room 101",
        "capacity": 30,
        "instructor": "Jane Doe",
        "delivery_mode": "hybrid"
    }
    
    created = temp_store.create(workshop_data)
    
    assert "id" in created
    assert created["id"] is not None
    assert len(created["id"]) > 0
    assert created["title"] == workshop_data["title"]


def test_create_multiple_workshops_have_unique_ids(temp_store):
    """Test that multiple workshops get unique IDs"""
    workshop1 = temp_store.create({"title": "Workshop 1", "date": "2024-01-01", "time": "10:00", "capacity": 10, "delivery_mode": "online"})
    workshop2 = temp_store.create({"title": "Workshop 2", "date": "2024-01-02", "time": "11:00", "capacity": 20, "delivery_mode": "online"})
    
    assert workshop1["id"] != workshop2["id"]


def test_get_by_id_returns_workshop(temp_store):
    """Test that get_by_id() returns the correct workshop"""
    workshop_data = {
        "title": "Test Workshop",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    created = temp_store.create(workshop_data)
    retrieved = temp_store.get_by_id(created["id"])
    
    assert retrieved is not None
    assert retrieved["id"] == created["id"]
    assert retrieved["title"] == workshop_data["title"]


def test_get_by_id_returns_none_for_nonexistent_id(temp_store):
    """Test that get_by_id() returns None for non-existent ID"""
    result = temp_store.get_by_id("nonexistent-id")
    assert result is None


def test_get_all_returns_empty_array_when_no_workshops(temp_store):
    """Test that get_all() returns empty array when no workshops exist"""
    workshops = temp_store.get_all()
    assert workshops == []


def test_get_all_returns_all_workshops(temp_store):
    """Test that get_all() returns all workshops in creation order"""
    workshop1 = temp_store.create({"title": "First", "date": "2024-01-01", "time": "10:00", "capacity": 10, "delivery_mode": "online"})
    workshop2 = temp_store.create({"title": "Second", "date": "2024-01-02", "time": "11:00", "capacity": 20, "delivery_mode": "online"})
    workshop3 = temp_store.create({"title": "Third", "date": "2024-01-03", "time": "12:00", "capacity": 30, "delivery_mode": "online"})
    
    all_workshops = temp_store.get_all()
    
    assert len(all_workshops) == 3
    assert all_workshops[0]["id"] == workshop1["id"]
    assert all_workshops[1]["id"] == workshop2["id"]
    assert all_workshops[2]["id"] == workshop3["id"]


def test_update_modifies_workshop(temp_store):
    """Test that update() modifies an existing workshop"""
    original = temp_store.create({
        "title": "Original Title",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    })
    
    updated_data = {
        "title": "Updated Title",
        "date": "2024-03-16",
        "time": "15:00",
        "capacity": 40,
        "delivery_mode": "hybrid"
    }
    
    updated = temp_store.update(original["id"], updated_data)
    
    assert updated is not None
    assert updated["id"] == original["id"]
    assert updated["title"] == "Updated Title"
    assert updated["date"] == "2024-03-16"


def test_update_returns_none_for_nonexistent_id(temp_store):
    """Test that update() returns None for non-existent ID"""
    result = temp_store.update("nonexistent-id", {"title": "Test"})
    assert result is None


def test_delete_removes_workshop(temp_store):
    """Test that delete() removes a workshop"""
    workshop = temp_store.create({
        "title": "To Delete",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    })
    
    result = temp_store.delete(workshop["id"])
    
    assert result is True
    assert temp_store.get_by_id(workshop["id"]) is None


def test_delete_returns_false_for_nonexistent_id(temp_store):
    """Test that delete() returns False for non-existent ID"""
    result = temp_store.delete("nonexistent-id")
    assert result is False


def test_atomic_write_maintains_valid_json(temp_store):
    """Test that atomic writes maintain valid JSON format"""
    temp_store.create({"title": "Workshop 1", "date": "2024-01-01", "time": "10:00", "capacity": 10, "delivery_mode": "online"})
    temp_store.create({"title": "Workshop 2", "date": "2024-01-02", "time": "11:00", "capacity": 20, "delivery_mode": "online"})
    
    # Verify file contains valid JSON
    with open(temp_store.file_path, 'r') as f:
        data = json.load(f)
    
    assert isinstance(data, list)
    assert len(data) == 2


def test_create_applies_default_status(temp_store):
    """Test that create() applies default status 'pending' when not provided"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    created = temp_store.create(workshop_data)
    
    assert created["status"] == "pending"


def test_create_applies_default_signups_enabled(temp_store):
    """Test that create() applies default signups_enabled True when not provided"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    created = temp_store.create(workshop_data)
    
    assert created["signups_enabled"] is True


def test_create_preserves_provided_status(temp_store):
    """Test that create() preserves status when explicitly provided"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "status": "ongoing"
    }
    
    created = temp_store.create(workshop_data)
    
    assert created["status"] == "ongoing"


def test_create_preserves_provided_signups_enabled(temp_store):
    """Test that create() preserves signups_enabled when explicitly provided"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "signups_enabled": False
    }
    
    created = temp_store.create(workshop_data)
    
    assert created["signups_enabled"] is False


def test_get_by_id_applies_defaults_for_existing_data(temp_store):
    """Test that get_by_id() applies defaults for workshops without new fields"""
    # Manually create a workshop without new fields (simulating old data)
    workshop_data = {
        "id": "test-id-123",
        "title": "Old Workshop",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    # Write directly to file to bypass create() defaults
    workshops = [workshop_data]
    temp_store._write_workshops(workshops)
    
    # Retrieve and verify defaults are applied
    retrieved = temp_store.get_by_id("test-id-123")
    
    assert retrieved is not None
    assert retrieved["status"] == "pending"
    assert retrieved["signups_enabled"] is True


def test_get_all_applies_defaults_for_existing_data(temp_store):
    """Test that get_all() applies defaults for workshops without new fields"""
    # Manually create workshops without new fields (simulating old data)
    workshops_data = [
        {
            "id": "test-id-1",
            "title": "Old Workshop 1",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "online"
        },
        {
            "id": "test-id-2",
            "title": "Old Workshop 2",
            "date": "2024-03-16",
            "time": "15:00",
            "capacity": 20,
            "delivery_mode": "hybrid"
        }
    ]
    
    # Write directly to file to bypass create() defaults
    temp_store._write_workshops(workshops_data)
    
    # Retrieve and verify defaults are applied
    all_workshops = temp_store.get_all()
    
    assert len(all_workshops) == 2
    for workshop in all_workshops:
        assert workshop["status"] == "pending"
        assert workshop["signups_enabled"] is True


def test_update_preserves_status_and_signups_enabled(temp_store):
    """Test that update() preserves status and signups_enabled fields"""
    original = temp_store.create({
        "title": "Original Title",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "status": "ongoing",
        "signups_enabled": False
    })
    
    updated_data = {
        "title": "Updated Title",
        "date": "2024-03-16",
        "time": "15:00",
        "capacity": 40,
        "delivery_mode": "hybrid",
        "status": "completed",
        "signups_enabled": True
    }
    
    updated = temp_store.update(original["id"], updated_data)
    
    assert updated is not None
    assert updated["status"] == "completed"
    assert updated["signups_enabled"] is True


def test_backward_compatibility_does_not_modify_stored_data(temp_store):
    """Test that applying defaults does not modify the stored JSON file"""
    # Manually create a workshop without new fields
    workshop_data = {
        "id": "test-id-123",
        "title": "Old Workshop",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    # Write directly to file
    temp_store._write_workshops([workshop_data])
    
    # Retrieve (which applies defaults)
    temp_store.get_by_id("test-id-123")
    
    # Read raw file and verify defaults were NOT persisted
    with open(temp_store.file_path, 'r') as f:
        stored_data = json.load(f)
    
    assert len(stored_data) == 1
    assert "status" not in stored_data[0]
    assert "signups_enabled" not in stored_data[0]
