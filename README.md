# Workshop Management Backend

A Flask-based REST API for managing workshops, challenges, and participant registrations. The system provides comprehensive workshop management capabilities with JSON file-based persistence.

## Features

- Create, read, update, and delete workshops
- Filter workshops by date range and search by keywords
- Create challenges for workshops (organizers and participants)
- Register participants for workshops with capacity enforcement
- Prevent duplicate registrations
- JSON file-based data persistence
- Comprehensive input validation
- Standardized JSON response format

## Requirements

- Python 3.8 or higher
- Flask 2.0 or higher

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd workshop-management-backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

1. Start the Flask development server:
```bash
python app.py
```

The API will be available at `http://localhost:3535`

2. Test the API:
```bash
curl http://localhost:3535/workshops
```

## API Documentation

All API responses follow a standardized JSON format:

**Success Response:**
```json
{
  "success": true,
  "data": {}
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Error message",
  "data": {}
}
```

### Workshop Endpoints

#### Create Workshop

Create a new workshop with all necessary details.

**Endpoint:** `POST /workshops`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
```json
{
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
```

**Field Validation:**
- `title` (required): 1-200 characters
- `description` (optional): max 2000 characters
- `date` (required): ISO 8601 format (YYYY-MM-DD)
- `time` (required): time string (e.g., "14:00")
- `duration` (required): positive integer (minutes)
- `location` (optional): max 500 characters
- `capacity` (required): positive integer
- `instructor` (optional): max 200 characters
- `delivery_mode` (required): "online", "face-to-face", or "hybrid"

**Success Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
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
}
```

**Error Response (400):**
```json
{
  "success": false,
  "error": "Invalid delivery_mode: must be one of online, face-to-face, hybrid",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:3535/workshops \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Basics",
    "description": "Learn Python fundamentals",
    "date": "2024-03-15",
    "time": "14:00",
    "duration": 120,
    "location": "Room 101",
    "capacity": 30,
    "instructor": "Jane Doe",
    "delivery_mode": "hybrid"
  }'
```

**Example with Python requests:**
```python
import requests

url = "http://localhost:3535/workshops"
headers = {"Content-Type": "application/json"}
data = {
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

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

#### List All Workshops

Retrieve all workshops with optional filtering and search.

**Endpoint:** `GET /workshops`

**Query Parameters:**
- `start_date` (optional): ISO 8601 date (YYYY-MM-DD) - filter workshops on or after this date
- `end_date` (optional): ISO 8601 date (YYYY-MM-DD) - filter workshops on or before this date
- `search` (optional): keyword to search in title and description (case-insensitive)

**Success Response (200):**
```json
{
  "success": true,
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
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
  ]
}
```

**Example with curl:**
```bash
# List all workshops
curl http://localhost:3535/workshops

# Filter by date range
curl "http://localhost:3535/workshops?start_date=2024-03-01&end_date=2024-03-31"

# Search by keyword
curl "http://localhost:3535/workshops?search=python"

# Combine filters
curl "http://localhost:3535/workshops?start_date=2024-03-01&search=python"
```

**Example with Python requests:**
```python
import requests

# List all workshops
response = requests.get("http://localhost:3535/workshops")
print(response.json())

# Filter by date range
params = {"start_date": "2024-03-01", "end_date": "2024-03-31"}
response = requests.get("http://localhost:3535/workshops", params=params)
print(response.json())

# Search by keyword
params = {"search": "python"}
response = requests.get("http://localhost:3535/workshops", params=params)
print(response.json())
```

#### Get Workshop by ID

Retrieve detailed information about a specific workshop.

**Endpoint:** `GET /workshops/<id>`

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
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
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

**Example with curl:**
```bash
curl http://localhost:3535/workshops/550e8400-e29b-41d4-a716-446655440000
```

**Example with Python requests:**
```python
import requests

workshop_id = "550e8400-e29b-41d4-a716-446655440000"
response = requests.get(f"http://localhost:3535/workshops/{workshop_id}")
print(response.json())
```

#### Update Workshop

Update an existing workshop's details.

**Endpoint:** `PUT /workshops/<id>`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
```json
{
  "title": "Advanced Python",
  "description": "Deep dive into Python",
  "date": "2024-03-20",
  "time": "15:00",
  "duration": 180,
  "location": "Room 202",
  "capacity": 25,
  "instructor": "John Smith",
  "delivery_mode": "online"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Advanced Python",
    "description": "Deep dive into Python",
    "date": "2024-03-20",
    "time": "15:00",
    "duration": 180,
    "location": "Room 202",
    "capacity": 25,
    "instructor": "John Smith",
    "delivery_mode": "online"
  }
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X PUT http://localhost:3535/workshops/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Advanced Python",
    "description": "Deep dive into Python",
    "date": "2024-03-20",
    "time": "15:00",
    "duration": 180,
    "location": "Room 202",
    "capacity": 25,
    "instructor": "John Smith",
    "delivery_mode": "online"
  }'
```

**Example with Python requests:**
```python
import requests

workshop_id = "550e8400-e29b-41d4-a716-446655440000"
url = f"http://localhost:3535/workshops/{workshop_id}"
headers = {"Content-Type": "application/json"}
data = {
    "title": "Advanced Python",
    "description": "Deep dive into Python",
    "date": "2024-03-20",
    "time": "15:00",
    "duration": 180,
    "location": "Room 202",
    "capacity": 25,
    "instructor": "John Smith",
    "delivery_mode": "online"
}

response = requests.put(url, json=data, headers=headers)
print(response.json())
```

#### Delete Workshop

Delete a workshop permanently.

**Endpoint:** `DELETE /workshops/<id>`

**Success Response (200):**
```json
{
  "success": true,
  "data": {}
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X DELETE http://localhost:3535/workshops/550e8400-e29b-41d4-a716-446655440000
```

**Example with Python requests:**
```python
import requests

workshop_id = "550e8400-e29b-41d4-a716-446655440000"
response = requests.delete(f"http://localhost:3535/workshops/{workshop_id}")
print(response.json())
```

### Challenge Endpoints

#### Create Organizer Challenge

Create a challenge for a specific workshop (organizer).

**Endpoint:** `POST /workshops/<workshop_id>/challenges`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
```json
{
  "title": "Build a Calculator",
  "description": "Create a simple calculator application using Python"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "workshop_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Build a Calculator",
    "description": "Create a simple calculator application using Python",
    "created_by": "organizer"
  }
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:3535/workshops/550e8400-e29b-41d4-a716-446655440000/challenges \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Build a Calculator",
    "description": "Create a simple calculator application using Python"
  }'
```

**Example with Python requests:**
```python
import requests

workshop_id = "550e8400-e29b-41d4-a716-446655440000"
url = f"http://localhost:3535/workshops/{workshop_id}/challenges"
headers = {"Content-Type": "application/json"}
data = {
    "title": "Build a Calculator",
    "description": "Create a simple calculator application using Python"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

#### Create Participant Challenge

Create a challenge as a participant (limited to one per participant).

**Endpoint:** `POST /challenges`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
```json
{
  "title": "My Custom Challenge",
  "description": "A challenge I created for practice",
  "participant_id": "participant@example.com"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "title": "My Custom Challenge",
    "description": "A challenge I created for practice",
    "created_by": "participant",
    "participant_id": "participant@example.com"
  }
}
```

**Error Response (403):**
```json
{
  "success": false,
  "error": "Participant has already created a challenge",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:3535/challenges \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Custom Challenge",
    "description": "A challenge I created for practice",
    "participant_id": "participant@example.com"
  }'
```

**Example with Python requests:**
```python
import requests

url = "http://localhost:3535/challenges"
headers = {"Content-Type": "application/json"}
data = {
    "title": "My Custom Challenge",
    "description": "A challenge I created for practice",
    "participant_id": "participant@example.com"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

### Registration Endpoints

#### Register for Workshop

Register a participant for a workshop.

**Endpoint:** `POST /workshops/<workshop_id>/registrations`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
```json
{
  "participant_name": "John Smith",
  "participant_email": "john.smith@example.com"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "880e8400-e29b-41d4-a716-446655440003",
    "workshop_id": "550e8400-e29b-41d4-a716-446655440000",
    "participant_name": "John Smith",
    "participant_email": "john.smith@example.com",
    "registered_at": "2024-03-01T10:30:00Z"
  }
}
```

**Error Response (404):**
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

**Error Response (409 - Duplicate):**
```json
{
  "success": false,
  "error": "Participant already registered for this workshop",
  "data": {}
}
```

**Error Response (409 - Capacity):**
```json
{
  "success": false,
  "error": "Workshop is at full capacity",
  "data": {}
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:3535/workshops/550e8400-e29b-41d4-a716-446655440000/registrations \
  -H "Content-Type: application/json" \
  -d '{
    "participant_name": "John Smith",
    "participant_email": "john.smith@example.com"
  }'
```

**Example with Python requests:**
```python
import requests

workshop_id = "550e8400-e29b-41d4-a716-446655440000"
url = f"http://localhost:3535/workshops/{workshop_id}/registrations"
headers = {"Content-Type": "application/json"}
data = {
    "participant_name": "John Smith",
    "participant_email": "john.smith@example.com"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

#### List All Registrations

Retrieve all registrations across all workshops.

**Endpoint:** `GET /registrations`

**Success Response (200):**
```json
{
  "success": true,
  "data": [
    {
      "id": "880e8400-e29b-41d4-a716-446655440003",
      "workshop_id": "550e8400-e29b-41d4-a716-446655440000",
      "participant_name": "John Smith",
      "participant_email": "john.smith@example.com",
      "registered_at": "2024-03-01T10:30:00Z"
    }
  ]
}
```

**Example with curl:**
```bash
curl http://localhost:3535/registrations
```

**Example with Python requests:**
```python
import requests

response = requests.get("http://localhost:3535/registrations")
print(response.json())
```

## HTTP Status Codes

The API uses the following HTTP status codes:

- `200 OK`: Successful GET, PUT, DELETE operations
- `201 Created`: Successful POST operations (resource created)
- `400 Bad Request`: Invalid input data, validation failures, malformed JSON
- `404 Not Found`: Resource does not exist
- `409 Conflict`: Business rule violation (duplicate registration, capacity exceeded, participant challenge limit)
- `415 Unsupported Media Type`: Invalid Content-Type header
- `500 Internal Server Error`: Unexpected server errors

## Data Persistence

All data is stored in JSON files in the project directory:

- `workshops.json`: Workshop data
- `challenges.json`: Challenge data
- `registrations.json`: Registration data

These files are automatically created when the application starts if they don't exist.

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_routes.py

# Run property-based tests
pytest tests/test_workshop_service.py -v
```

## Project Structure

```
workshop-management-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Application factory and configuration
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── workshop_routes.py  # Workshop endpoints
│   │   ├── challenge_routes.py # Challenge endpoints
│   │   └── registration_routes.py # Registration endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── workshop_service.py # Workshop business logic
│   │   ├── challenge_service.py # Challenge business logic
│   │   └── registration_service.py # Registration business logic
│   ├── stores/
│   │   ├── __init__.py
│   │   ├── workshop_store.py   # Workshop data persistence
│   │   ├── challenge_store.py  # Challenge data persistence
│   │   └── registration_store.py # Registration data persistence
│   └── validators/
│       ├── __init__.py
│       └── request_validator.py # Input validation
├── tests/
│   ├── __init__.py
│   ├── test_routes.py
│   ├── test_workshop_service.py
│   ├── test_challenge_service.py
│   ├── test_registration_service.py
│   └── test_request_validator.py
├── app.py                      # Application entry point
├── requirements.txt            # Python dependencies
├── workshops.json              # Workshop data (auto-generated)
├── challenges.json             # Challenge data (auto-generated)
├── registrations.json          # Registration data (auto-generated)
└── README.md                   # This file
```

## Troubleshooting

### Port Already in Use

If you see an error that port 3535 is already in use:

```bash
# Find the process using the port (Linux/macOS)
lsof -i :3535

# Find the process using the port (Windows)
netstat -ano | findstr :3535

# Kill the process or change the port in app.py and app/main.py
```

### JSON File Corruption

If JSON files become corrupted:

1. Stop the server
2. Delete the corrupted JSON file(s)
3. Restart the server (files will be recreated with empty arrays)

### Import Errors

If you encounter import errors:

```bash
# Ensure you're in the project root directory
cd workshop-management-backend

# Reinstall dependencies
pip install -r requirements.txt

# Verify Python version
python --version  # Should be 3.8 or higher
```

### Content-Type Errors

All POST and PUT requests must include the `Content-Type: application/json` header:

```bash
# Correct
curl -X POST http://localhost:3535/workshops \
  -H "Content-Type: application/json" \
  -d '{"title": "Test"}'

# Incorrect (will return 415 error)
curl -X POST http://localhost:3535/workshops \
  -d '{"title": "Test"}'
```

### Validation Errors

If you receive validation errors, check that:

- All required fields are present
- Field values meet length constraints
- Date format is YYYY-MM-DD
- Email format is valid
- delivery_mode is one of: "online", "face-to-face", "hybrid"
- Numeric fields (capacity, duration) are positive integers

## License

[Your License Here]

## Contributing

[Your Contributing Guidelines Here]
