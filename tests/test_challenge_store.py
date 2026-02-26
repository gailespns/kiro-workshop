"""
Unit tests for ChallengeStore class.
"""

import json
import os
import pytest
from app.stores.challenge_store import ChallengeStore


@pytest.fixture
def temp_challenge_file(tmp_path):
    """Fixture to provide a temporary challenge file path."""
    file_path = tmp_path / "challenges.json"
    return str(file_path)


@pytest.fixture
def challenge_store(temp_challenge_file):
    """Fixture to provide a ChallengeStore instance with temporary file."""
    return ChallengeStore(temp_challenge_file)


def test_file_initialization_creates_empty_array(temp_challenge_file):
    """Test that file initialization creates an empty array."""
    # Create store (which initializes the file)
    ChallengeStore(temp_challenge_file)
    
    # Verify file exists and contains empty array
    assert os.path.exists(temp_challenge_file)
    with open(temp_challenge_file, 'r') as f:
        data = json.load(f)
    assert data == []


def test_create_generates_unique_id(challenge_store):
    """Test that create() generates a unique ID for the challenge."""
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app",
        "workshop_id": "workshop-123",
        "created_by": "organizer"
    }
    
    created_challenge = challenge_store.create(challenge_data)
    
    # Verify ID was generated
    assert "id" in created_challenge
    assert created_challenge["id"] is not None
    assert len(created_challenge["id"]) > 0
    
    # Verify all original data is preserved
    assert created_challenge["title"] == challenge_data["title"]
    assert created_challenge["description"] == challenge_data["description"]
    assert created_challenge["workshop_id"] == challenge_data["workshop_id"]
    assert created_challenge["created_by"] == challenge_data["created_by"]


def test_create_persists_to_file(challenge_store, temp_challenge_file):
    """Test that create() persists the challenge to the file."""
    challenge_data = {
        "title": "My Challenge",
        "description": "A test challenge",
        "created_by": "participant",
        "participant_id": "participant@example.com"
    }
    
    created_challenge = challenge_store.create(challenge_data)
    
    # Read directly from file
    with open(temp_challenge_file, 'r') as f:
        challenges = json.load(f)
    
    # Verify challenge is in file
    assert len(challenges) == 1
    assert challenges[0]["id"] == created_challenge["id"]
    assert challenges[0]["title"] == challenge_data["title"]


def test_get_by_participant_returns_participant_challenges(challenge_store):
    """Test that get_by_participant() returns challenges for a specific participant."""
    # Create challenges for different participants
    challenge1 = challenge_store.create({
        "title": "Challenge 1",
        "description": "First challenge",
        "created_by": "participant",
        "participant_id": "participant1@example.com"
    })
    
    challenge2 = challenge_store.create({
        "title": "Challenge 2",
        "description": "Second challenge",
        "created_by": "participant",
        "participant_id": "participant2@example.com"
    })
    
    challenge3 = challenge_store.create({
        "title": "Challenge 3",
        "description": "Third challenge",
        "created_by": "participant",
        "participant_id": "participant1@example.com"
    })
    
    # Get challenges for participant1
    participant1_challenges = challenge_store.get_by_participant("participant1@example.com")
    
    # Verify correct challenges returned
    assert len(participant1_challenges) == 2
    challenge_ids = [c["id"] for c in participant1_challenges]
    assert challenge1["id"] in challenge_ids
    assert challenge3["id"] in challenge_ids
    assert challenge2["id"] not in challenge_ids


def test_get_by_participant_returns_empty_list_when_no_challenges(challenge_store):
    """Test that get_by_participant() returns empty list when participant has no challenges."""
    result = challenge_store.get_by_participant("nonexistent@example.com")
    assert result == []


def test_get_all_returns_all_challenges(challenge_store):
    """Test that get_all() returns all challenges."""
    # Create multiple challenges
    challenge1 = challenge_store.create({
        "title": "Challenge 1",
        "description": "First challenge",
        "workshop_id": "workshop-1",
        "created_by": "organizer"
    })
    
    challenge2 = challenge_store.create({
        "title": "Challenge 2",
        "description": "Second challenge",
        "created_by": "participant",
        "participant_id": "participant@example.com"
    })
    
    # Get all challenges
    all_challenges = challenge_store.get_all()
    
    # Verify all challenges returned
    assert len(all_challenges) == 2
    challenge_ids = [c["id"] for c in all_challenges]
    assert challenge1["id"] in challenge_ids
    assert challenge2["id"] in challenge_ids


def test_get_all_returns_empty_array_when_no_challenges(challenge_store):
    """Test that get_all() returns empty array when no challenges exist."""
    result = challenge_store.get_all()
    assert result == []


def test_multiple_creates_generate_unique_ids(challenge_store):
    """Test that multiple create() calls generate unique IDs."""
    challenge1 = challenge_store.create({
        "title": "Challenge 1",
        "description": "First challenge",
        "workshop_id": "workshop-1",
        "created_by": "organizer"
    })
    
    challenge2 = challenge_store.create({
        "title": "Challenge 2",
        "description": "Second challenge",
        "workshop_id": "workshop-1",
        "created_by": "organizer"
    })
    
    challenge3 = challenge_store.create({
        "title": "Challenge 3",
        "description": "Third challenge",
        "workshop_id": "workshop-2",
        "created_by": "organizer"
    })
    
    # Verify all IDs are unique
    ids = [challenge1["id"], challenge2["id"], challenge3["id"]]
    assert len(ids) == len(set(ids))  # All IDs are unique


def test_create_with_new_fields(challenge_store):
    """Test that create() handles title, description, and html_content fields."""
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app",
        "html_content": "<h2>Challenge Details</h2><p>Build a calculator with basic operations.</p>",
        "workshop_id": "workshop-123",
        "created_by": "organizer"
    }
    
    created_challenge = challenge_store.create(challenge_data)
    
    # Verify all fields are preserved
    assert created_challenge["title"] == challenge_data["title"]
    assert created_challenge["description"] == challenge_data["description"]
    assert created_challenge["html_content"] == challenge_data["html_content"]
    assert created_challenge["workshop_id"] == challenge_data["workshop_id"]
    assert created_challenge["created_by"] == challenge_data["created_by"]


def test_create_with_empty_html_content(challenge_store):
    """Test that create() allows empty html_content."""
    challenge_data = {
        "title": "Simple Challenge",
        "description": "A challenge with no HTML content",
        "html_content": "",
        "workshop_id": "workshop-123",
        "created_by": "organizer"
    }
    
    created_challenge = challenge_store.create(challenge_data)
    
    # Verify empty html_content is preserved
    assert created_challenge["html_content"] == ""


def test_backward_compatibility_applies_defaults(challenge_store, temp_challenge_file):
    """Test that reading challenges without new fields applies default values."""
    # Manually write a challenge without the new fields to the file
    old_challenge = {
        "id": "old-challenge-id",
        "workshop_id": "workshop-123",
        "created_by": "organizer"
    }
    
    with open(temp_challenge_file, 'w') as f:
        json.dump([old_challenge], f)
    
    # Read challenges through the store
    challenges = challenge_store.get_all()
    
    # Verify default values are applied
    assert len(challenges) == 1
    assert challenges[0]["id"] == "old-challenge-id"
    assert challenges[0]["title"] == "Challenge"
    assert challenges[0]["description"] == ""
    assert challenges[0]["html_content"] == ""


def test_backward_compatibility_preserves_existing_fields(challenge_store, temp_challenge_file):
    """Test that backward compatibility doesn't overwrite existing new fields."""
    # Manually write a challenge with some new fields
    challenge_with_title = {
        "id": "challenge-with-title",
        "title": "Existing Title",
        "workshop_id": "workshop-123",
        "created_by": "organizer"
    }
    
    with open(temp_challenge_file, 'w') as f:
        json.dump([challenge_with_title], f)
    
    # Read challenges through the store
    challenges = challenge_store.get_all()
    
    # Verify existing title is preserved and defaults are applied for missing fields
    assert len(challenges) == 1
    assert challenges[0]["title"] == "Existing Title"
    assert challenges[0]["description"] == ""
    assert challenges[0]["html_content"] == ""


def test_get_by_participant_with_new_fields(challenge_store):
    """Test that get_by_participant() works with new fields."""
    challenge_data = {
        "title": "Participant Challenge",
        "description": "A challenge created by a participant",
        "html_content": "<p>Challenge content</p>",
        "created_by": "participant",
        "participant_id": "participant@example.com"
    }
    
    created_challenge = challenge_store.create(challenge_data)
    
    # Get challenges by participant
    participant_challenges = challenge_store.get_by_participant("participant@example.com")
    
    # Verify challenge is returned with all fields
    assert len(participant_challenges) == 1
    assert participant_challenges[0]["id"] == created_challenge["id"]
    assert participant_challenges[0]["title"] == challenge_data["title"]
    assert participant_challenges[0]["description"] == challenge_data["description"]
    assert participant_challenges[0]["html_content"] == challenge_data["html_content"]
