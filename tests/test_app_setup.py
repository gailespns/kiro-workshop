"""
Unit tests for Flask application setup and error handlers.

Tests verify that the application initializes correctly, error handlers work,
and logging is configured properly.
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
def cleanup_log_file():
    """Clean up log file before and after each test"""
    log_file = 'workshop_api.log'
    if os.path.exists(log_file):
        try:
            os.remove(log_file)
        except PermissionError:
            pass  # File is locked, skip cleanup
    yield
    if os.path.exists(log_file):
        try:
            os.remove(log_file)
        except PermissionError:
            pass  # File is locked, skip cleanup


def test_app_creation():
    """Test that the Flask application can be created"""
    app = create_app()
    assert app is not None
    assert app.name == 'app.main'


def test_404_error_handler(client):
    """Test that 404 errors return proper JSON response"""
    response = client.get('/nonexistent')
    assert response.status_code == 404
    assert response.content_type == 'application/json'
    
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'error' in data
    assert data['data'] == {}


def test_415_unsupported_media_type(client):
    """Test that POST requests without JSON Content-Type return 415"""
    response = client.post('/workshops', data='not json', content_type='text/plain')
    assert response.status_code == 415
    assert response.content_type == 'application/json'
    
    data = json.loads(response.data)
    assert data['success'] is False
    assert 'Content-Type' in data['error']
    assert data['data'] == {}


def test_content_type_header_set(client):
    """Test that all responses have Content-Type: application/json"""
    response = client.get('/nonexistent')
    assert response.content_type == 'application/json'


def test_valid_json_content_type_accepted(client):
    """Test that requests with application/json Content-Type are accepted"""
    # This will return 404 since the route doesn't exist yet, but it should pass Content-Type validation
    response = client.post('/workshops', 
                          data=json.dumps({}), 
                          content_type='application/json')
    # Should not return 415 (Unsupported Media Type)
    assert response.status_code != 415


def test_logging_configured():
    """Test that logging is configured and log file is created on error"""
    app = create_app()
    
    # Trigger an error to create log file
    with app.test_client() as client:
        client.get('/nonexistent')
    
    # Check that log file exists
    assert os.path.exists('workshop_api.log')
