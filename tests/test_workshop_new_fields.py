"""
Integration tests for new workshop fields (status and signups_enabled)
"""

import json
import os
import pytest
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    """Create a test client with temporary data files"""
    # Set up temporary data directory
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    
    # Create empty JSON files
    (data_dir / "workshops.json").write_text("[]")
    (data_dir / "challenges.json").write_text("[]")
    (data_dir / "registrations.json").write_text("[]")
    
    # Create app with test configuration
    app = create_app()
    app.config['TESTING'] = True
    
    # Override data file paths
    from app.stores.workshop_store import WorkshopStore
    from app.stores.challenge_store import ChallengeStore
    from app.stores.registration_store import RegistrationStore
    
    app.workshop_store = WorkshopStore(str(data_dir / "workshops.json"))
    app.challenge_store = ChallengeStore(str(data_dir / "challenges.json"))
    app.registration_store = RegistrationStore(str(data_dir / "registrations.json"))
    
    with app.test_client() as client:
        yield client


def test_create_workshop_includes_default_status_and_signups_enabled(client):
    """Test that creating a workshop returns default status and signups_enabled"""
    workshop_data = {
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
    
    response = client.post('/workshops',
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    
    assert data['success'] is True
    assert 'data' in data
    assert data['data']['status'] == 'pending'
    assert data['data']['signups_enabled'] is True


def test_create_workshop_preserves_provided_status(client):
    """Test that creating a workshop with explicit status preserves it"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "status": "ongoing"
    }
    
    response = client.post('/workshops',
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    
    assert data['data']['status'] == 'ongoing'


def test_create_workshop_preserves_provided_signups_enabled(client):
    """Test that creating a workshop with explicit signups_enabled preserves it"""
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "signups_enabled": False
    }
    
    response = client.post('/workshops',
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    
    assert data['data']['signups_enabled'] is False


def test_get_workshop_includes_status_and_signups_enabled(client):
    """Test that retrieving a workshop includes status and signups_enabled"""
    # Create a workshop
    workshop_data = {
        "title": "Python Basics",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online"
    }
    
    create_response = client.post('/workshops',
                                  data=json.dumps(workshop_data),
                                  content_type='application/json')
    workshop_id = json.loads(create_response.data)['data']['id']
    
    # Retrieve the workshop
    response = client.get(f'/workshops/{workshop_id}')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    assert data['success'] is True
    assert 'status' in data['data']
    assert 'signups_enabled' in data['data']
    assert data['data']['status'] == 'pending'
    assert data['data']['signups_enabled'] is True


def test_list_workshops_includes_status_and_signups_enabled(client):
    """Test that listing workshops includes status and signups_enabled for all workshops"""
    # Create multiple workshops
    workshops = [
        {
            "title": "Workshop 1",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "online"
        },
        {
            "title": "Workshop 2",
            "date": "2024-03-16",
            "time": "15:00",
            "capacity": 20,
            "delivery_mode": "hybrid",
            "status": "ongoing",
            "signups_enabled": False
        }
    ]
    
    created_ids = []
    for workshop in workshops:
        response = client.post('/workshops',
                              data=json.dumps(workshop),
                              content_type='application/json')
        created_ids.append(json.loads(response.data)['data']['id'])
    
    # List all workshops
    response = client.get('/workshops')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    assert data['success'] is True
    
    # Find our created workshops
    created_workshops = [w for w in data['data'] if w['id'] in created_ids]
    assert len(created_workshops) == 2
    
    # Check first workshop has defaults
    workshop1 = next(w for w in created_workshops if w['title'] == 'Workshop 1')
    assert workshop1['status'] == 'pending'
    assert workshop1['signups_enabled'] is True
    
    # Check second workshop has provided values
    workshop2 = next(w for w in created_workshops if w['title'] == 'Workshop 2')
    assert workshop2['status'] == 'ongoing'
    assert workshop2['signups_enabled'] is False


def test_update_workshop_preserves_status_and_signups_enabled(client):
    """Test that updating a workshop preserves status and signups_enabled"""
    # Create a workshop
    workshop_data = {
        "title": "Original Title",
        "date": "2024-03-15",
        "time": "14:00",
        "capacity": 30,
        "delivery_mode": "online",
        "status": "ongoing",
        "signups_enabled": False
    }
    
    create_response = client.post('/workshops',
                                  data=json.dumps(workshop_data),
                                  content_type='application/json')
    workshop_id = json.loads(create_response.data)['data']['id']
    
    # Update the workshop
    update_data = {
        "title": "Updated Title",
        "date": "2024-03-16",
        "time": "15:00",
        "capacity": 40,
        "delivery_mode": "hybrid",
        "status": "completed",
        "signups_enabled": True
    }
    
    response = client.put(f'/workshops/{workshop_id}',
                         data=json.dumps(update_data),
                         content_type='application/json')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    
    assert data['data']['status'] == 'completed'
    assert data['data']['signups_enabled'] is True
