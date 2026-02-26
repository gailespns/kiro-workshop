"""
Unit tests for Flask API routes.

Tests verify that all routes are properly registered and handle requests correctly.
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


# Remove the autouse cleanup fixture since we're doing it in the client fixture
# @pytest.fixture(autouse=True)
# def cleanup_data_files():
#     """Clean up data files before and after each test"""
#     ...


def test_workshop_routes_registered(client):
    """Test that workshop routes are registered"""
    # Test POST /workshops
    response = client.post('/workshops', 
                          data=json.dumps({
                              "title": "Test Workshop",
                              "date": "2024-03-15",
                              "time": "14:00",
                              "duration": 120,
                              "capacity": 30,
                              "delivery_mode": "online"
                          }),
                          content_type='application/json')
    assert response.status_code in [201, 400]  # Either success or validation error
    
    # Test GET /workshops
    response = client.get('/workshops')
    assert response.status_code == 200


def test_challenge_routes_registered(client):
    """Test that challenge routes are registered"""
    # Test POST /challenges
    response = client.post('/challenges',
                          data=json.dumps({
                              "title": "Test Challenge",
                              "description": "Test description",
                              "participant_id": "test@example.com"
                          }),
                          content_type='application/json')
    assert response.status_code in [201, 400, 403]  # Success, validation error, or forbidden
    
    # Test POST /workshops/<id>/challenges
    response = client.post('/workshops/test-id/challenges',
                          data=json.dumps({
                              "title": "Test Challenge",
                              "description": "Test description"
                          }),
                          content_type='application/json')
    assert response.status_code in [201, 400, 404]  # Success, validation error, or not found


def test_registration_routes_registered(client):
    """Test that registration routes are registered"""
    # Test GET /registrations
    response = client.get('/registrations')
    assert response.status_code == 200
    
    # Test POST /workshops/<id>/registrations
    response = client.post('/workshops/test-id/registrations',
                          data=json.dumps({
                              "participant_name": "Test User",
                              "participant_email": "test@example.com"
                          }),
                          content_type='application/json')
    assert response.status_code in [201, 400, 404, 409]  # Success, validation error, not found, or conflict


def test_workshop_create_and_retrieve(client):
    """Test creating and retrieving a workshop"""
    # Create workshop
    create_response = client.post('/workshops',
                                 data=json.dumps({
                                     "title": "Python Basics",
                                     "description": "Learn Python fundamentals",
                                     "date": "2024-03-15",
                                     "time": "14:00",
                                     "duration": 120,
                                     "location": "Room 101",
                                     "capacity": 30,
                                     "instructor": "Jane Doe",
                                     "delivery_mode": "hybrid"
                                 }),
                                 content_type='application/json')
    
    assert create_response.status_code == 201
    create_data = json.loads(create_response.data)
    assert create_data['success'] is True
    assert 'id' in create_data['data']
    
    workshop_id = create_data['data']['id']
    
    # Retrieve workshop
    get_response = client.get(f'/workshops/{workshop_id}')
    assert get_response.status_code == 200
    get_data = json.loads(get_response.data)
    assert get_data['success'] is True
    assert get_data['data']['title'] == "Python Basics"


def test_workshop_list(client):
    """Test listing workshops"""
    response = client.get('/workshops')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['success'] is True
    assert isinstance(data['data'], list)


def test_malformed_json_returns_400(client):
    """Test that malformed JSON returns 400 error"""
    response = client.post('/workshops',
                          data='{"invalid json',
                          content_type='application/json')
    
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'JSON' in data['error']


def test_unsupported_content_type_returns_415(client):
    """Test that unsupported Content-Type returns 415 error"""
    response = client.post('/workshops',
                          data='title=Test&date=2024-03-15',
                          content_type='application/x-www-form-urlencoded')
    
    assert response.status_code == 415
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'Content-Type' in data['error'] or 'application/json' in data['error']


def test_all_routes_return_json_content_type(client):
    """Test that all routes return Content-Type: application/json"""
    # Test GET /workshops
    response = client.get('/workshops')
    assert response.content_type == 'application/json'
    
    # Test POST /workshops (with valid data)
    response = client.post('/workshops',
                          data=json.dumps({
                              "title": "Test",
                              "date": "2024-03-15",
                              "time": "14:00",
                              "capacity": 30,
                              "delivery_mode": "online"
                          }),
                          content_type='application/json')
    assert response.content_type == 'application/json'
    
    # Test GET /registrations
    response = client.get('/registrations')
    assert response.content_type == 'application/json'


def test_workshop_update(client):
    """Test updating a workshop"""
    # Create workshop
    create_response = client.post('/workshops',
                                 data=json.dumps({
                                     "title": "Original Title",
                                     "date": "2024-03-15",
                                     "time": "14:00",
                                     "capacity": 30,
                                     "delivery_mode": "online"
                                 }),
                                 content_type='application/json')
    
    workshop_id = json.loads(create_response.data)['data']['id']
    
    # Update workshop
    update_response = client.put(f'/workshops/{workshop_id}',
                                 data=json.dumps({
                                     "title": "Updated Title",
                                     "date": "2024-03-16",
                                     "time": "15:00",
                                     "capacity": 40,
                                     "delivery_mode": "hybrid"
                                 }),
                                 content_type='application/json')
    
    assert update_response.status_code == 200
    update_data = json.loads(update_response.data)
    assert update_data['success'] is True
    assert update_data['data']['title'] == "Updated Title"


def test_workshop_delete(client):
    """Test deleting a workshop"""
    # Create workshop
    create_response = client.post('/workshops',
                                 data=json.dumps({
                                     "title": "To Delete",
                                     "date": "2024-03-15",
                                     "time": "14:00",
                                     "capacity": 30,
                                     "delivery_mode": "online"
                                 }),
                                 content_type='application/json')
    
    workshop_id = json.loads(create_response.data)['data']['id']
    
    # Delete workshop
    delete_response = client.delete(f'/workshops/{workshop_id}')
    
    assert delete_response.status_code == 200
    delete_data = json.loads(delete_response.data)
    assert delete_data['success'] is True
    assert delete_data['data'] == {}
    
    # Verify workshop is deleted
    get_response = client.get(f'/workshops/{workshop_id}')
    assert get_response.status_code == 404


def test_workshop_not_found_returns_404(client):
    """Test that non-existent workshop returns 404"""
    response = client.get('/workshops/non-existent-id')
    
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'not found' in data['error'].lower()
    assert data['data'] == {}


def test_workshop_filter_by_date_range(client):
    """Test filtering workshops by date range"""
    # Create workshops with different dates
    client.post('/workshops',
               data=json.dumps({
                   "title": "Workshop 1",
                   "date": "2024-03-10",
                   "time": "14:00",
                   "capacity": 30,
                   "delivery_mode": "online"
               }),
               content_type='application/json')
    
    client.post('/workshops',
               data=json.dumps({
                   "title": "Workshop 2",
                   "date": "2024-03-20",
                   "time": "14:00",
                   "capacity": 30,
                   "delivery_mode": "online"
               }),
               content_type='application/json')
    
    # Filter by date range
    response = client.get('/workshops?start_date=2024-03-15&end_date=2024-03-25')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert len(data['data']) == 1
    assert data['data'][0]['title'] == "Workshop 2"


def test_workshop_search_by_keyword(client):
    """Test searching workshops by keyword"""
    # Create workshops
    client.post('/workshops',
               data=json.dumps({
                   "title": "Python Basics",
                   "description": "Learn Python",
                   "date": "2024-03-15",
                   "time": "14:00",
                   "capacity": 30,
                   "delivery_mode": "online"
               }),
               content_type='application/json')
    
    client.post('/workshops',
               data=json.dumps({
                   "title": "Java Advanced",
                   "description": "Advanced Java",
                   "date": "2024-03-16",
                   "time": "14:00",
                   "capacity": 30,
                   "delivery_mode": "online"
               }),
               content_type='application/json')
    
    # Search by keyword
    response = client.get('/workshops?search=Python')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert len(data['data']) == 1
    assert data['data'][0]['title'] == "Python Basics"


def test_challenge_creation_for_workshop(client):
    """Test creating a challenge for a workshop"""
    # Create workshop
    workshop_response = client.post('/workshops',
                                   data=json.dumps({
                                       "title": "Test Workshop",
                                       "date": "2024-03-15",
                                       "time": "14:00",
                                       "capacity": 30,
                                       "delivery_mode": "online"
                                   }),
                                   content_type='application/json')
    
    workshop_id = json.loads(workshop_response.data)['data']['id']
    
    # Create challenge
    challenge_response = client.post(f'/workshops/{workshop_id}/challenges',
                                    data=json.dumps({
                                        "title": "Build Calculator",
                                        "description": "Create a calculator app"
                                    }),
                                    content_type='application/json')
    
    assert challenge_response.status_code == 201
    challenge_data = json.loads(challenge_response.data)
    assert challenge_data['success'] is True
    assert challenge_data['data']['title'] == "Build Calculator"
    assert challenge_data['data']['workshop_id'] == workshop_id


def test_participant_challenge_creation(client):
    """Test creating a participant challenge"""
    response = client.post('/challenges',
                          data=json.dumps({
                              "title": "My Challenge",
                              "description": "Custom challenge",
                              "participant_id": "participant@example.com"
                          }),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['data']['title'] == "My Challenge"
    assert data['data']['participant_id'] == "participant@example.com"


def test_participant_challenge_limit(client):
    """Test that participant can only create one challenge"""
    # Create first challenge
    client.post('/challenges',
               data=json.dumps({
                   "title": "Challenge 1",
                   "description": "First challenge",
                   "participant_id": "participant@example.com"
               }),
               content_type='application/json')
    
    # Try to create second challenge
    response = client.post('/challenges',
                          data=json.dumps({
                              "title": "Challenge 2",
                              "description": "Second challenge",
                              "participant_id": "participant@example.com"
                          }),
                          content_type='application/json')
    
    assert response.status_code == 403
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'already created' in data['error'].lower()


def test_registration_creation(client):
    """Test creating a registration"""
    # Create workshop
    workshop_response = client.post('/workshops',
                                   data=json.dumps({
                                       "title": "Test Workshop",
                                       "date": "2024-03-15",
                                       "time": "14:00",
                                       "capacity": 30,
                                       "delivery_mode": "online"
                                   }),
                                   content_type='application/json')
    
    workshop_id = json.loads(workshop_response.data)['data']['id']
    
    # Create registration
    registration_response = client.post(f'/workshops/{workshop_id}/registrations',
                                       data=json.dumps({
                                           "participant_name": "John Smith",
                                           "participant_email": "john@example.com"
                                       }),
                                       content_type='application/json')
    
    assert registration_response.status_code == 201
    registration_data = json.loads(registration_response.data)
    assert registration_data['success'] is True
    assert registration_data['data']['participant_name'] == "John Smith"
    assert registration_data['data']['workshop_id'] == workshop_id


def test_duplicate_registration_returns_409(client):
    """Test that duplicate registration returns 409"""
    # Create workshop
    workshop_response = client.post('/workshops',
                                   data=json.dumps({
                                       "title": "Test Workshop",
                                       "date": "2024-03-15",
                                       "time": "14:00",
                                       "capacity": 30,
                                       "delivery_mode": "online"
                                   }),
                                   content_type='application/json')
    
    workshop_id = json.loads(workshop_response.data)['data']['id']
    
    # Create first registration
    client.post(f'/workshops/{workshop_id}/registrations',
               data=json.dumps({
                   "participant_name": "John Smith",
                   "participant_email": "john@example.com"
               }),
               content_type='application/json')
    
    # Try to create duplicate registration
    response = client.post(f'/workshops/{workshop_id}/registrations',
                          data=json.dumps({
                              "participant_name": "John Smith",
                              "participant_email": "john@example.com"
                          }),
                          content_type='application/json')
    
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'already registered' in data['error'].lower()


def test_capacity_enforcement(client):
    """Test that workshop capacity is enforced"""
    # Create workshop with capacity of 2
    workshop_response = client.post('/workshops',
                                   data=json.dumps({
                                       "title": "Test Workshop",
                                       "date": "2024-03-15",
                                       "time": "14:00",
                                       "capacity": 2,
                                       "delivery_mode": "online"
                                   }),
                                   content_type='application/json')
    
    workshop_id = json.loads(workshop_response.data)['data']['id']
    
    # Create first registration
    client.post(f'/workshops/{workshop_id}/registrations',
               data=json.dumps({
                   "participant_name": "Participant 1",
                   "participant_email": "participant1@example.com"
               }),
               content_type='application/json')
    
    # Create second registration
    client.post(f'/workshops/{workshop_id}/registrations',
               data=json.dumps({
                   "participant_name": "Participant 2",
                   "participant_email": "participant2@example.com"
               }),
               content_type='application/json')
    
    # Try to create third registration (should fail)
    response = client.post(f'/workshops/{workshop_id}/registrations',
                          data=json.dumps({
                              "participant_name": "Participant 3",
                              "participant_email": "participant3@example.com"
                          }),
                          content_type='application/json')
    
    assert response.status_code == 409
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'capacity' in data['error'].lower()


def test_list_registrations(client):
    """Test listing all registrations"""
    # Create workshop
    workshop_response = client.post('/workshops',
                                   data=json.dumps({
                                       "title": "Test Workshop",
                                       "date": "2024-03-15",
                                       "time": "14:00",
                                       "capacity": 30,
                                       "delivery_mode": "online"
                                   }),
                                   content_type='application/json')
    
    workshop_id = json.loads(workshop_response.data)['data']['id']
    
    # Create registrations
    client.post(f'/workshops/{workshop_id}/registrations',
               data=json.dumps({
                   "participant_name": "Participant 1",
                   "participant_email": "participant1@example.com"
               }),
               content_type='application/json')
    
    client.post(f'/workshops/{workshop_id}/registrations',
               data=json.dumps({
                   "participant_name": "Participant 2",
                   "participant_email": "participant2@example.com"
               }),
               content_type='application/json')
    
    # List registrations
    response = client.get('/registrations')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert len(data['data']) == 2


def test_error_response_format(client):
    """Test that error responses follow the standard format"""
    # Test 404 error
    response = client.get('/workshops/non-existent-id')
    data = json.loads(response.data)
    assert 'success' in data
    assert 'error' in data
    assert 'data' in data
    assert data['success'] is False
    assert data['data'] == {}
    
    # Test 400 error
    response = client.post('/workshops',
                          data=json.dumps({
                              "title": "Test"
                              # Missing required fields
                          }),
                          content_type='application/json')
    data = json.loads(response.data)
    assert 'success' in data
    assert 'error' in data
    assert 'data' in data
    assert data['success'] is False
    assert data['data'] == {}


def test_success_response_format(client):
    """Test that success responses follow the standard format"""
    # Test successful creation
    response = client.post('/workshops',
                          data=json.dumps({
                              "title": "Test Workshop",
                              "date": "2024-03-15",
                              "time": "14:00",
                              "capacity": 30,
                              "delivery_mode": "online"
                          }),
                          content_type='application/json')
    
    data = json.loads(response.data)
    assert 'success' in data
    assert 'data' in data
    assert data['success'] is True
    assert isinstance(data['data'], dict)
    
    # Test successful list
    response = client.get('/workshops')
    data = json.loads(response.data)
    assert 'success' in data
    assert 'data' in data
    assert data['success'] is True
    assert isinstance(data['data'], list)



def test_list_challenges_organizer_access(client):
    """Test organizer can list challenges regardless of workshop status."""
    # Create a workshop
    workshop_data = {
        "title": "Python Workshop",
        "description": "Learn Python",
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
    workshop_id = response.get_json()['data']['id']
    
    # Create a challenge
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # List challenges as organizer
    response = client.get(f'/workshops/{workshop_id}/challenges?user_role=organizer')
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert len(data['data']) == 1
    assert data['data'][0]['title'] == "Build a Calculator"


def test_list_challenges_participant_pending_denied(client):
    """Test participant cannot list challenges during pending status."""
    # Create a workshop (default status is pending)
    workshop_data = {
        "title": "Python Workshop",
        "description": "Learn Python",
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
    workshop_id = response.get_json()['data']['id']
    
    # Create a challenge
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # Try to list challenges as participant
    response = client.get(f'/workshops/{workshop_id}/challenges?user_role=participant&participant_email=test@example.com')
    assert response.status_code == 403
    data = response.get_json()
    assert data['success'] is False
    assert "not available during pending status" in data['error']


def test_list_challenges_registered_participant_ongoing(client):
    """Test registered participant can list challenges during ongoing status."""
    # Create a workshop with ongoing status
    workshop_data = {
        "title": "Python Workshop",
        "description": "Learn Python",
        "date": "2024-03-15",
        "time": "14:00",
        "duration": 120,
        "location": "Room 101",
        "capacity": 30,
        "instructor": "Jane Doe",
        "delivery_mode": "hybrid",
        "status": "ongoing"
    }
    
    response = client.post('/workshops', 
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    assert response.status_code == 201
    workshop_id = response.get_json()['data']['id']
    
    # Register a participant
    registration_data = {
        "participant_name": "Test User",
        "participant_email": "test@example.com"
    }
    
    response = client.post(f'/workshops/{workshop_id}/registrations',
                          data=json.dumps(registration_data),
                          content_type='application/json')
    # This will fail because status is ongoing, not pending
    # Let's update the workshop to pending first, register, then update to ongoing
    
    # Update workshop to pending
    response = client.patch(f'/workshops/{workshop_id}/status',
                           data=json.dumps({"status": "pending"}),
                           content_type='application/json')
    assert response.status_code == 200
    
    # Register participant
    response = client.post(f'/workshops/{workshop_id}/registrations',
                          data=json.dumps(registration_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # Update workshop to ongoing
    response = client.patch(f'/workshops/{workshop_id}/status',
                           data=json.dumps({"status": "ongoing"}),
                           content_type='application/json')
    assert response.status_code == 200
    
    # Create a challenge
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # List challenges as registered participant
    response = client.get(f'/workshops/{workshop_id}/challenges?user_role=participant&participant_email=test@example.com')
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert len(data['data']) == 1
    assert data['data'][0]['title'] == "Build a Calculator"


def test_list_challenges_unregistered_participant_ongoing_denied(client):
    """Test unregistered participant cannot list challenges during ongoing status."""
    # Create a workshop with ongoing status
    workshop_data = {
        "title": "Python Workshop",
        "description": "Learn Python",
        "date": "2024-03-15",
        "time": "14:00",
        "duration": 120,
        "location": "Room 101",
        "capacity": 30,
        "instructor": "Jane Doe",
        "delivery_mode": "hybrid",
        "status": "ongoing"
    }
    
    response = client.post('/workshops', 
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    assert response.status_code == 201
    workshop_id = response.get_json()['data']['id']
    
    # Create a challenge
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # Try to list challenges as unregistered participant
    response = client.get(f'/workshops/{workshop_id}/challenges?user_role=participant&participant_email=unregistered@example.com')
    assert response.status_code == 403
    data = response.get_json()
    assert data['success'] is False
    assert "Only registered participants can view challenges" in data['error']


def test_list_challenges_participant_completed_denied(client):
    """Test participant cannot list challenges during completed status."""
    # Create a workshop with completed status
    workshop_data = {
        "title": "Python Workshop",
        "description": "Learn Python",
        "date": "2024-03-15",
        "time": "14:00",
        "duration": 120,
        "location": "Room 101",
        "capacity": 30,
        "instructor": "Jane Doe",
        "delivery_mode": "hybrid",
        "status": "completed"
    }
    
    response = client.post('/workshops', 
                          data=json.dumps(workshop_data),
                          content_type='application/json')
    assert response.status_code == 201
    workshop_id = response.get_json()['data']['id']
    
    # Create a challenge
    challenge_data = {
        "title": "Build a Calculator",
        "description": "Create a simple calculator app"
    }
    
    response = client.post(f'/workshops/{workshop_id}/challenges',
                          data=json.dumps(challenge_data),
                          content_type='application/json')
    assert response.status_code == 201
    
    # Try to list challenges as participant
    response = client.get(f'/workshops/{workshop_id}/challenges?user_role=participant&participant_email=test@example.com')
    assert response.status_code == 403
    data = response.get_json()
    assert data['success'] is False
    assert "Workshop has ended" in data['error']


def test_list_challenges_workshop_not_found(client):
    """Test listing challenges for non-existent workshop returns 404."""
    response = client.get('/workshops/non-existent-id/challenges?user_role=organizer')
    assert response.status_code == 404
    data = response.get_json()
    assert data['success'] is False
    assert "not found" in data['error'].lower()
