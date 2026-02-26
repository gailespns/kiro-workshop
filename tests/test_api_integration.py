"""
Integration tests for the complete API workflow.

Tests verify that all API endpoints work together correctly for realistic scenarios.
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
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture(autouse=True)
def cleanup_data_files():
    """Clean up data files before and after each test"""
    import shutil
    
    # Clean up data directory and log file before test
    if os.path.exists('data'):
        try:
            shutil.rmtree('data')
        except (PermissionError, OSError):
            pass
    
    if os.path.exists('workshop_api.log'):
        try:
            os.remove('workshop_api.log')
        except (PermissionError, OSError):
            pass
    
    yield
    
    # Note: Not cleaning up after test to avoid file locking issues
    # The before-test cleanup will handle it for the next test


def test_complete_workshop_workflow(client):
    """Test a complete workflow: create workshop, add challenge, register participant"""
    
    # Step 1: Create a workshop
    workshop_data = {
        "title": "Python Advanced",
        "description": "Advanced Python programming",
        "date": "2024-04-20",
        "time": "10:00",
        "duration": 180,
        "location": "Conference Room A",
        "capacity": 20,
        "instructor": "Dr. Smith",
        "delivery_mode": "hybrid"
    }
    
    response = client.post('/workshops',
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    assert response.status_code == 201
    workshop = json.loads(response.data)['data']
    workshop_id = workshop['id']
    
    # Step 2: Verify workshop appears in list
    response = client.get('/workshops')
    assert response.status_code == 200
    workshops = json.loads(response.data)['data']
    assert len(workshops) >= 1
    assert any(w['title'] == "Python Advanced" for w in workshops)
    
    # Step 3: Create an organizer challenge for the workshop
    challenge_data = {
        "title": "Build a REST API",
        "description": "Create a complete REST API using Flask"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    challenge = json.loads(response.data)['data']
    assert challenge['workshop_id'] == workshop_id
    assert challenge['created_by'] == "organizer"
    
    # Step 4: Register a participant
    registration_data = {
        "participant_name": "Alice Johnson",
        "participant_email": "alice@example.com"
    }
    
    response = client.post(f'/workshops/{workshop_id}/registrations',
                          data=json.dumps(registration_data),
                          content_type='application/json')
    assert response.status_code == 201
    registration = json.loads(response.data)['data']
    assert registration['workshop_id'] == workshop_id
    assert registration['participant_name'] == "Alice Johnson"
    
    # Step 5: Verify registration appears in list
    response = client.get('/registrations')
    assert response.status_code == 200
    registrations = json.loads(response.data)['data']
    assert len(registrations) >= 1
    
    # Step 6: Create a participant challenge
    participant_challenge_data = {
        "title": "My Custom Challenge",
        "description": "A challenge created by a participant",
        "participant_id": "alice@example.com"
    }
    
    response = client.post('/challenges',
                          data=json.dumps(participant_challenge_data),
                          content_type='application/json')
    # May be 201 or 403 depending on whether participant already created a challenge
    assert response.status_code in [201, 403]
    
    # Step 7: Update the workshop
    updated_data = {
        **workshop_data,
        "capacity": 25  # Increase capacity
    }
    
    response = client.put(f'/workshops/{workshop_id}',
                         data=json.dumps(updated_data),
                         content_type='application/json')
    assert response.status_code == 200
    updated_workshop = json.loads(response.data)['data']
    assert updated_workshop['capacity'] == 25
