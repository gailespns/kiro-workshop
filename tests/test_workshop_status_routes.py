"""
Unit tests for workshop status update endpoint.

Tests verify that the PATCH /workshops/{id}/status endpoint works correctly.
"""

import pytest
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app


@pytest.fixture
def client():
    """Create a test client for the Flask application"""
    # Clean up data files before creating app
    data_files = ['data/workshops.json', 'data/challenges.json', 'data/registrations.json', 'workshop_api.log']
    for file in data_files:
        if os.path.exists(file):
            try:
                os.remove(file)
            except (PermissionError, OSError):
                pass
    
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    # Initialize empty files
    for file in ['data/workshops.json', 'data/challenges.json', 'data/registrations.json']:
        with open(file, 'w') as f:
            json.dump([], f)
    
    # Create fresh app
    app = create_app()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client
    
    # Clean up after test
    for file in data_files:
        if os.path.exists(file):
            try:
                os.remove(file)
            except (PermissionError, OSError):
                pass


def test_update_workshop_status_success(client):
    """Test successful status update returns 200 with updated workshop"""
    # Create a workshop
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
    
    create_response = client.post('/workshops',
                                  data=json.dumps(workshop_data),
                                  content_type='application/json')
    assert create_response.status_code == 201
    workshop_id = create_response.get_json()['data']['id']
    
    # Update status to ongoing
    update_response = client.patch(f'/workshops/{workshop_id}/status',
                                   data=json.dumps({"status": "ongoing"}),
                                   content_type='application/json')
    
    assert update_response.status_code == 200
    response_data = update_response.get_json()
    assert response_data['success'] is True
    assert response_data['data']['status'] == "ongoing"
    assert response_data['data']['id'] == workshop_id


def test_update_workshop_status_to_completed(client):
    """Test updating status to completed"""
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
    workshop_id = create_response.get_json()['data']['id']
    
    # Update status to completed
    update_response = client.patch(f'/workshops/{workshop_id}/status',
                                   data=json.dumps({"status": "completed"}),
                                   content_type='application/json')
    
    assert update_response.status_code == 200
    response_data = update_response.get_json()
    assert response_data['data']['status'] == "completed"


def test_update_workshop_status_nonexistent_workshop_returns_404(client):
    """Test that updating status for non-existent workshop returns 404"""
    update_response = client.patch('/workshops/nonexistent-id/status',
                                   data=json.dumps({"status": "ongoing"}),
                                   content_type='application/json')
    
    assert update_response.status_code == 404
    response_data = update_response.get_json()
    assert response_data['success'] is False
    assert "Workshop not found" in response_data['error']


def test_update_workshop_status_invalid_status_returns_400(client):
    """Test that invalid status value returns 400"""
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
    workshop_id = create_response.get_json()['data']['id']
    
    # Try to update with invalid status
    update_response = client.patch(f'/workshops/{workshop_id}/status',
                                   data=json.dumps({"status": "invalid"}),
                                   content_type='application/json')
    
    assert update_response.status_code == 400
    response_data = update_response.get_json()
    assert response_data['success'] is False
    assert "Invalid status" in response_data['error']


def test_update_workshop_status_malformed_json_returns_400(client):
    """Test that malformed JSON returns 400"""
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
    workshop_id = create_response.get_json()['data']['id']
    
    # Send malformed JSON
    update_response = client.patch(f'/workshops/{workshop_id}/status',
                                   data='{"status": invalid}',
                                   content_type='application/json')
    
    assert update_response.status_code == 400
    response_data = update_response.get_json()
    assert response_data['success'] is False
    assert "valid JSON" in response_data['error']


def test_update_workshop_status_persists_change(client):
    """Test that status update persists when retrieving workshop"""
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
    workshop_id = create_response.get_json()['data']['id']
    
    # Update status
    client.patch(f'/workshops/{workshop_id}/status',
                data=json.dumps({"status": "ongoing"}),
                content_type='application/json')
    
    # Retrieve workshop and verify status persisted
    get_response = client.get(f'/workshops/{workshop_id}')
    assert get_response.status_code == 200
    response_data = get_response.get_json()
    assert response_data['data']['status'] == "ongoing"
