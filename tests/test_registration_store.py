"""
Unit tests for RegistrationStore
"""

import json
import os
import pytest
from app.stores.registration_store import RegistrationStore


@pytest.fixture
def temp_registration_file(tmp_path):
    """Create a temporary registration file for testing."""
    file_path = tmp_path / "test_registrations.json"
    return str(file_path)


@pytest.fixture
def registration_store(temp_registration_file):
    """Create a RegistrationStore instance with temporary file."""
    return RegistrationStore(temp_registration_file)


def test_file_initialization(temp_registration_file):
    """Test that file is initialized with empty array."""
    store = RegistrationStore(temp_registration_file)
    
    # Verify file exists
    assert os.path.exists(temp_registration_file)
    
    # Verify file contains empty array
    with open(temp_registration_file, 'r') as f:
        data = json.load(f)
    assert data == []


def test_create_generates_unique_id(registration_store):
    """Test that create() generates unique IDs."""
    registration1 = {
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    }
    registration2 = {
        "workshop_id": "workshop-2",
        "participant_name": "Jane Smith",
        "participant_email": "jane@example.com"
    }
    
    created1 = registration_store.create(registration1)
    created2 = registration_store.create(registration2)
    
    # Verify IDs are generated and unique
    assert "id" in created1
    assert "id" in created2
    assert created1["id"] != created2["id"]


def test_create_adds_timestamp(registration_store):
    """Test that create() adds registered_at timestamp."""
    registration = {
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    }
    
    created = registration_store.create(registration)
    
    # Verify timestamp is added
    assert "registered_at" in created
    assert created["registered_at"].endswith("Z")
    assert "T" in created["registered_at"]  # ISO 8601 format


def test_get_by_workshop(registration_store):
    """Test get_by_workshop() returns registrations for specific workshop."""
    registration1 = registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    })
    registration2 = registration_store.create({
        "workshop_id": "workshop-2",
        "participant_name": "Jane Smith",
        "participant_email": "jane@example.com"
    })
    registration3 = registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "Bob Johnson",
        "participant_email": "bob@example.com"
    })
    
    # Get registrations for workshop-1
    workshop1_registrations = registration_store.get_by_workshop("workshop-1")
    
    assert len(workshop1_registrations) == 2
    assert registration1 in workshop1_registrations
    assert registration3 in workshop1_registrations
    assert registration2 not in workshop1_registrations


def test_get_by_workshop_empty(registration_store):
    """Test get_by_workshop() returns empty list when no registrations."""
    registrations = registration_store.get_by_workshop("nonexistent-workshop")
    assert registrations == []


def test_get_by_email_and_workshop(registration_store):
    """Test get_by_email_and_workshop() finds existing registration."""
    registration = registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    })
    
    # Find the registration
    found = registration_store.get_by_email_and_workshop("john@example.com", "workshop-1")
    
    assert found is not None
    assert found["id"] == registration["id"]
    assert found["participant_email"] == "john@example.com"
    assert found["workshop_id"] == "workshop-1"


def test_get_by_email_and_workshop_not_found(registration_store):
    """Test get_by_email_and_workshop() returns None when not found."""
    registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    })
    
    # Try to find non-existent registration
    found = registration_store.get_by_email_and_workshop("jane@example.com", "workshop-1")
    assert found is None
    
    # Try with wrong workshop
    found = registration_store.get_by_email_and_workshop("john@example.com", "workshop-2")
    assert found is None


def test_get_all(registration_store):
    """Test get_all() returns all registrations."""
    registration1 = registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    })
    registration2 = registration_store.create({
        "workshop_id": "workshop-2",
        "participant_name": "Jane Smith",
        "participant_email": "jane@example.com"
    })
    
    all_registrations = registration_store.get_all()
    
    assert len(all_registrations) == 2
    assert registration1 in all_registrations
    assert registration2 in all_registrations


def test_get_all_empty(registration_store):
    """Test get_all() returns empty array when no registrations."""
    registrations = registration_store.get_all()
    assert registrations == []


def test_atomic_write(registration_store, temp_registration_file):
    """Test that writes are atomic (no .tmp file left behind)."""
    registration_store.create({
        "workshop_id": "workshop-1",
        "participant_name": "John Doe",
        "participant_email": "john@example.com"
    })
    
    # Verify no temporary file exists
    temp_file = f"{temp_registration_file}.tmp"
    assert not os.path.exists(temp_file)
    
    # Verify main file exists and is valid JSON
    assert os.path.exists(temp_registration_file)
    with open(temp_registration_file, 'r') as f:
        data = json.load(f)
    assert len(data) == 1
