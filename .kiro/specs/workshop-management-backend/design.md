# Design Document: Workshop Management Backend

## Overview

The Workshop Management Backend is a Flask-based REST API that provides comprehensive workshop management capabilities. The system enables organizers to create, update, and manage workshops while allowing participants to discover, register for, and contribute challenges to workshops. The architecture emphasizes simplicity through JSON file-based persistence while maintaining data integrity and enforcing business rules such as capacity limits and duplicate prevention.

### Key Design Goals

- **Simplicity**: File-based JSON storage eliminates database dependencies
- **RESTful Design**: Standard HTTP methods and status codes for predictable API behavior
- **Data Integrity**: Validation at multiple layers ensures consistent data quality
- **Scalability Considerations**: Modular design allows future migration to database storage
- **Clear Separation**: Distinct layers for API routing, business logic, validation, and persistence

### System Boundaries

The system handles:
- Workshop CRUD operations with delivery mode support (online, face-to-face, hybrid)
- Challenge creation by both organizers and participants (with participant limits)
- Participant registration with capacity enforcement and duplicate prevention
- Filtering and searching workshops by date range and keywords
- JSON file-based data persistence

The system does NOT handle:
- User authentication or authorization
- Payment processing
- Email notifications
- Real-time updates or websockets
- File uploads for workshop materials

## Architecture

### High-Level Architecture

The system follows a layered architecture pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                     Flask Application                        │
│                    (app.py / main.py)                        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (Routes)                      │
│  - Workshop Routes (/workshops/*)                            │
│  - Challenge Routes (/challenges/*)                          │
│  - Registration Routes (/registrations/*)                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Business Logic Layer                       │
│  - WorkshopService                                           │
│  - ChallengeService                                          │
│  - RegistrationService                                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Validation Layer                          │
│  - RequestValidator                                          │
│  - DataConstraintValidator                                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Persistence Layer                          │
│  - WorkshopStore                                             │
│  - ChallengeStore                                            │
│  - RegistrationStore                                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      File System                             │
│  - workshops.json                                            │
│  - challenges.json                                           │
│  - registrations.json                                        │
└─────────────────────────────────────────────────────────────┘
```

### Layer Responsibilities

**API Layer (Routes)**
- HTTP request/response handling
- Route parameter extraction
- Status code mapping
- Error response formatting
- Content-Type negotiation

**Business Logic Layer (Services)**
- Orchestrates operations across stores
- Implements business rules (capacity checks, duplicate prevention)
- Coordinates validation and persistence
- Generates unique IDs
- Implements filtering and search logic

**Validation Layer**
- Request data validation (presence, format, type)
- Data constraint validation (length, range, enum values)
- Returns structured validation errors

**Persistence Layer (Stores)**
- JSON file read/write operations
- Data serialization/deserialization
- File locking for concurrent access
- Atomic write operations
- File creation and initialization

### Design Patterns

**Repository Pattern**: Store classes abstract data access, allowing future storage backend changes without affecting business logic.

**Service Layer Pattern**: Service classes encapsulate business logic and coordinate between validation and persistence layers.

**Dependency Injection**: Services receive store instances, enabling testing with mock stores.

**Fail-Fast Validation**: Validation occurs early in the request pipeline, preventing invalid data from reaching business logic.

## Components and Interfaces

### API Routes

#### Workshop Routes

```python
POST   /workshops              # Create workshop
GET    /workshops              # List all workshops (supports filtering/search)
GET    /workshops/<id>         # Get workshop by ID
PUT    /workshops/<id>         # Update workshop
DELETE /workshops/<id>         # Delete workshop
```

**Response Examples**:

POST /workshops (Success - 201):
```json
{
  "success": true,
  "data": {
    "id": "uuid-1",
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

GET /workshops (Success - 200):
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid-1",
      "title": "Python Basics",
      "date": "2024-03-15",
      ...
    }
  ]
}
```

GET /workshops/<id> (Not Found - 404):
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

PUT /workshops/<id> (Validation Error - 400):
```json
{
  "success": false,
  "error": "Invalid delivery_mode: must be one of online, face-to-face, hybrid",
  "data": {}
}
```

DELETE /workshops/<id> (Success - 200):
```json
{
  "success": true,
  "data": {}
}
```

Query parameters for GET /workshops:
- `start_date` (optional): ISO 8601 date (YYYY-MM-DD)
- `end_date` (optional): ISO 8601 date (YYYY-MM-DD)
- `search` (optional): keyword for title/description search

#### Challenge Routes

```python
POST   /workshops/<workshop_id>/challenges    # Create challenge (organizer)
POST   /challenges                            # Create challenge (participant)
```

**Response Examples**:

POST /workshops/<workshop_id>/challenges (Success - 201):
```json
{
  "success": true,
  "data": {
    "id": "uuid-2",
    "workshop_id": "uuid-1",
    "title": "Build a Calculator",
    "description": "Create a simple calculator app",
    "created_by": "organizer"
  }
}
```

POST /challenges (Conflict - 409):
```json
{
  "success": false,
  "error": "Participant has already created a challenge",
  "data": {}
}
```

#### Registration Routes

```python
POST   /workshops/<workshop_id>/registrations # Register for workshop
GET    /registrations                         # List all registrations
```

**Response Examples**:

POST /workshops/<workshop_id>/registrations (Success - 201):
```json
{
  "success": true,
  "data": {
    "id": "uuid-4",
    "workshop_id": "uuid-1",
    "participant_name": "John Smith",
    "participant_email": "john@example.com",
    "registered_at": "2024-03-01T10:30:00Z"
  }
}
```

POST /workshops/<workshop_id>/registrations (Capacity Exceeded - 409):
```json
{
  "success": false,
  "error": "Workshop is at full capacity",
  "data": {}
}
```

GET /registrations (Success - 200):
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid-4",
      "workshop_id": "uuid-1",
      "participant_name": "John Smith",
      "participant_email": "john@example.com",
      "registered_at": "2024-03-01T10:30:00Z"
    }
  ]
}
```

### Service Layer Interfaces

#### WorkshopService

```python
class WorkshopService:
    def __init__(self, workshop_store: WorkshopStore, validator: RequestValidator):
        pass
    
    def create_workshop(self, data: dict) -> tuple[dict, int]:
        """
        Creates a new workshop.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def get_workshop(self, workshop_id: str) -> tuple[dict, int]:
        """
        Retrieves a workshop by ID.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def list_workshops(self, start_date: str = None, end_date: str = None, 
                      search: str = None) -> tuple[dict, int]:
        """
        Lists workshops with optional filtering.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": [...]} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def update_workshop(self, workshop_id: str, data: dict) -> tuple[dict, int]:
        """
        Updates an existing workshop.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def delete_workshop(self, workshop_id: str) -> tuple[dict, int]:
        """
        Deletes a workshop.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {}} or {"success": False, "error": "...", "data": {}}
        """
        pass
```

#### ChallengeService

```python
class ChallengeService:
    def __init__(self, challenge_store: ChallengeStore, workshop_store: WorkshopStore,
                 validator: RequestValidator):
        pass
    
    def create_organizer_challenge(self, workshop_id: str, data: dict) -> tuple[dict, int]:
        """
        Creates a challenge for a workshop (organizer).
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def create_participant_challenge(self, participant_id: str, data: dict) -> tuple[dict, int]:
        """
        Creates a challenge by a participant (limited to one).
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
```

#### RegistrationService

```python
class RegistrationService:
    def __init__(self, registration_store: RegistrationStore, 
                 workshop_store: WorkshopStore, validator: RequestValidator):
        pass
    
    def create_registration(self, workshop_id: str, data: dict) -> tuple[dict, int]:
        """
        Registers a participant for a workshop.
        Enforces capacity limits and duplicate prevention.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": {...}} or {"success": False, "error": "...", "data": {}}
        """
        pass
    
    def list_registrations(self) -> tuple[dict, int]:
        """
        Lists all registrations.
        Returns: (response_dict with success/data/error, status_code)
        Response format: {"success": True, "data": [...]} or {"success": False, "error": "...", "data": {}}
        """
        pass
```

### Validation Layer Interface

#### RequestValidator

```python
class RequestValidator:
    def validate_workshop(self, data: dict) -> tuple[bool, list[str]]:
        """
        Validates workshop data.
        Returns: (is_valid, list of error messages)
        """
        pass
    
    def validate_challenge(self, data: dict, is_participant: bool = False) -> tuple[bool, list[str]]:
        """
        Validates challenge data.
        Returns: (is_valid, list of error messages)
        """
        pass
    
    def validate_registration(self, data: dict) -> tuple[bool, list[str]]:
        """
        Validates registration data.
        Returns: (is_valid, list of error messages)
        """
        pass
    
    def validate_date_format(self, date_str: str) -> bool:
        """
        Validates ISO 8601 date format (YYYY-MM-DD).
        Returns: True if valid, False otherwise
        """
        pass
    
    def validate_email_format(self, email: str) -> bool:
        """
        Validates email format.
        Returns: True if valid, False otherwise
        """
        pass
```

### Persistence Layer Interfaces

#### WorkshopStore

```python
class WorkshopStore:
    def __init__(self, file_path: str = "workshops.json"):
        pass
    
    def create(self, workshop: dict) -> dict:
        """
        Persists a new workshop.
        Returns: The created workshop with ID
        """
        pass
    
    def get_by_id(self, workshop_id: str) -> dict | None:
        """
        Retrieves a workshop by ID.
        Returns: Workshop dict or None if not found
        """
        pass
    
    def get_all(self) -> list[dict]:
        """
        Retrieves all workshops.
        Returns: List of workshop dicts
        """
        pass
    
    def update(self, workshop_id: str, workshop: dict) -> dict | None:
        """
        Updates an existing workshop.
        Returns: Updated workshop or None if not found
        """
        pass
    
    def delete(self, workshop_id: str) -> bool:
        """
        Deletes a workshop.
        Returns: True if deleted, False if not found
        """
        pass
```

#### ChallengeStore

```python
class ChallengeStore:
    def __init__(self, file_path: str = "challenges.json"):
        pass
    
    def create(self, challenge: dict) -> dict:
        """
        Persists a new challenge.
        Returns: The created challenge with ID
        """
        pass
    
    def get_by_participant(self, participant_id: str) -> list[dict]:
        """
        Retrieves challenges created by a participant.
        Returns: List of challenge dicts
        """
        pass
    
    def get_all(self) -> list[dict]:
        """
        Retrieves all challenges.
        Returns: List of challenge dicts
        """
        pass
```

#### RegistrationStore

```python
class RegistrationStore:
    def __init__(self, file_path: str = "registrations.json"):
        pass
    
    def create(self, registration: dict) -> dict:
        """
        Persists a new registration.
        Returns: The created registration with ID
        """
        pass
    
    def get_by_workshop(self, workshop_id: str) -> list[dict]:
        """
        Retrieves all registrations for a workshop.
        Returns: List of registration dicts
        """
        pass
    
    def get_by_email_and_workshop(self, email: str, workshop_id: str) -> dict | None:
        """
        Checks if a participant is already registered for a workshop.
        Returns: Registration dict or None
        """
        pass
    
    def get_all(self) -> list[dict]:
        """
        Retrieves all registrations.
        Returns: List of registration dicts
        """
        pass
```

## Data Models

### Workshop

```python
{
    "id": str,              # Unique identifier (UUID)
    "title": str,           # 1-200 characters
    "description": str,     # 0-2000 characters (optional)
    "date": str,            # ISO 8601 format (YYYY-MM-DD)
    "time": str,            # Time string (e.g., "14:00")
    "duration": int,        # Duration in minutes (positive integer)
    "location": str,        # 0-500 characters (optional)
    "capacity": int,        # Maximum participants (positive integer)
    "instructor": str,      # 0-200 characters (optional)
    "delivery_mode": str    # Enum: "online", "face-to-face", "hybrid"
}
```

### Challenge

```python
{
    "id": str,              # Unique identifier (UUID)
    "workshop_id": str,     # Reference to workshop (optional for participant challenges)
    "title": str,           # Challenge title
    "description": str,     # Challenge description
    "created_by": str,      # "organizer" or participant identifier
    "participant_id": str   # Present only for participant-created challenges
}
```

### Registration

```python
{
    "id": str,              # Unique identifier (UUID)
    "workshop_id": str,     # Reference to workshop
    "participant_name": str,# Participant's name
    "participant_email": str,# Participant's email (validated format)
    "registered_at": str    # ISO 8601 timestamp
}
```

### Success Response

```python
{
    "success": bool,        # True for successful requests
    "data": dict | list     # Response data (object or array)
}
```

### Error Response

```python
{
    "success": bool,        # False for failed requests
    "error": str,           # Human-readable error message
    "data": dict            # Empty object for failed requests
}
```

### Validation Rules Summary

**Workshop**:
- `title`: Required, 1-200 characters
- `description`: Optional, max 2000 characters
- `date`: Required, ISO 8601 format (YYYY-MM-DD)
- `time`: Required, string
- `duration`: Required, positive integer (minutes)
- `location`: Optional, max 500 characters
- `capacity`: Required, positive integer
- `instructor`: Optional, max 200 characters
- `delivery_mode`: Required, must be "online", "face-to-face", or "hybrid"

**Challenge**:
- `title`: Required
- `description`: Required
- `workshop_id`: Required for organizer challenges, optional for participant challenges
- `participant_id`: Required for participant challenges

**Registration**:
- `participant_name`: Required
- `participant_email`: Required, valid email format
- `workshop_id`: Must reference existing workshop

### File Storage Structure

**workshops.json**:
```json
[
    {
        "id": "uuid-1",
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
```

**challenges.json**:
```json
[
    {
        "id": "uuid-2",
        "workshop_id": "uuid-1",
        "title": "Build a Calculator",
        "description": "Create a simple calculator app",
        "created_by": "organizer"
    },
    {
        "id": "uuid-3",
        "title": "My Challenge",
        "description": "Participant's custom challenge",
        "created_by": "participant",
        "participant_id": "participant@example.com"
    }
]
```

**registrations.json**:
```json
[
    {
        "id": "uuid-4",
        "workshop_id": "uuid-1",
        "participant_name": "John Smith",
        "participant_email": "john@example.com",
        "registered_at": "2024-03-01T10:30:00Z"
    }
]
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, I identified several redundancies:
- Properties about persistence (e.g., "Store SHALL persist to JSON") are subsumed by round-trip properties (create then retrieve)
- Properties about implementation details (e.g., "Store SHALL retrieve from JSON") are covered by functional properties
- Multiple properties about ID uniqueness can be combined into one comprehensive property
- Properties about status codes are often redundant with the functional behavior they describe

The following properties represent the unique, non-redundant correctness guarantees for the system.

### Workshop Management Properties

#### Property 1: Workshop Creation Round-Trip

*For any* valid workshop data, creating a workshop via POST and then retrieving it via GET should return the same workshop data with an assigned unique ID.

**Validates: Requirements 1.1, 1.2, 1.8, 2.1, 2.3, 2.4**

#### Property 2: Workshop Validation Rejects Invalid Data

*For any* workshop data missing required fields (title, date, time, capacity, delivery_mode) or violating constraints (capacity non-positive, invalid date format, invalid delivery_mode), the API should return a 400 status and reject the creation.

**Validates: Requirements 1.3, 1.4, 1.5, 1.6, 1.7, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7**

#### Property 3: Non-Existent Workshop Returns 404

*For any* non-existent workshop ID, GET, PUT, and DELETE requests should return a 404 status.

**Validates: Requirements 2.2, 4.2, 5.2**

#### Property 4: Workshop List Completeness

*For any* set of created workshops, listing all workshops should return all of them in creation order (oldest first).

**Validates: Requirements 3.1, 3.3, 3.4**

#### Property 5: Workshop Update Round-Trip

*For any* existing workshop and valid update data, updating the workshop via PUT and then retrieving it should return the updated data.

**Validates: Requirements 4.1, 4.3, 4.4, 4.5**

#### Property 6: Workshop Deletion Removes Workshop

*For any* existing workshop, deleting it via DELETE should return 200 status with `{"success": true, "data": {}}`, and subsequent GET requests for that workshop should return 404 with `{"success": false, "error": "...", "data": {}}`.

**Validates: Requirements 5.1, 5.3**

#### Property 7: Date Range Filtering Correctness

*For any* set of workshops with various dates and any date range (start_date, end_date, or both), the filtered results should include only workshops whose dates fall within the specified range.

**Validates: Requirements 6.1, 6.2, 6.3, 6.5**

#### Property 8: Invalid Date Format Rejected

*For any* invalid date format in query parameters, the API should return a 400 status.

**Validates: Requirements 6.4**

#### Property 9: Keyword Search Matches Title or Description

*For any* set of workshops and any search keyword, the search results should include all workshops where the keyword appears in the title or description (case-insensitive).

**Validates: Requirements 7.1, 7.2, 7.3**

#### Property 10: All Responses Are Valid JSON

*For any* API request (successful or error), the response should be valid JSON with appropriate Content-Type header set to application/json, and follow the standardized format with `success`, `data`, and (for errors) `error` fields.

**Validates: Requirements 8.4, 10.2, 10.3**

### Challenge Management Properties

#### Property 11: Organizer Challenge Creation Round-Trip

*For any* existing workshop and valid challenge data, creating an organizer challenge via POST and then reading the challenges.json file should contain the challenge with a unique ID associated with the workshop.

**Validates: Requirements 11.1, 11.2, 11.3, 11.5, 11.6, 11.7**

#### Property 12: Challenge Requires Existing Workshop

*For any* non-existent workshop ID, attempting to create an organizer challenge should return a 404 status.

**Validates: Requirements 11.4**

#### Property 13: Participant Challenge Creation Round-Trip

*For any* valid participant challenge data with a participant identifier, creating a participant challenge via POST should return 201 status with `{"success": true, "data": {...}}` containing a unique challenge ID, and the challenge should be persisted.

**Validates: Requirements 12.1, 12.5, 12.6**

#### Property 14: Participant Challenge Limit Enforcement

*For any* participant identifier, after successfully creating one challenge, attempting to create a second challenge should return a 403 status.

**Validates: Requirements 12.3, 12.4**

#### Property 15: All Challenge IDs Are Unique

*For any* set of challenges (organizer and participant), all challenge IDs should be unique across the entire system.

**Validates: Requirements 11.2, 12.2**

### Registration Management Properties

#### Property 16: Registration Creation Round-Trip

*For any* existing workshop with available capacity and valid registration data, creating a registration via POST and then retrieving all registrations should include the new registration with a unique ID.

**Validates: Requirements 13.1, 13.2, 13.3, 13.5, 13.7, 13.8**

#### Property 17: Registration Requires Existing Workshop

*For any* non-existent workshop ID, attempting to create a registration should return a 404 status.

**Validates: Requirements 13.4**

#### Property 18: Email Validation

*For any* registration data with an invalid email format, the API should return a 400 status and reject the registration.

**Validates: Requirements 13.6**

#### Property 19: Registration List Completeness

*For any* set of created registrations, listing all registrations should return all of them with complete participant details and workshop IDs.

**Validates: Requirements 14.1, 14.3, 14.4**

#### Property 20: Duplicate Registration Prevention

*For any* participant email and workshop ID, after successfully registering once, attempting to register again with the same email and workshop ID should return a 409 status.

**Validates: Requirements 15.1, 15.2, 15.3**

#### Property 21: Workshop Capacity Enforcement

*For any* workshop with capacity N, after N successful registrations, attempting to register an additional participant should return a 409 status.

**Validates: Requirements 16.1, 16.2, 16.3, 16.4**

### Data Persistence Properties

#### Property 22: JSON Files Remain Valid

*For any* sequence of API operations (create, update, delete), all JSON data files (workshops.json, challenges.json, registrations.json) should remain valid JSON at all times.

**Validates: Requirements 17.5**

#### Property 23: All Entity IDs Are Unique

*For any* combination of workshops, challenges, and registrations created in the system, all IDs should be unique within their respective entity types.

**Validates: Requirements 1.2, 11.2, 12.2, 13.2**

## Error Handling

### Error Response Strategy

All API responses follow a consistent JSON format with a success indicator:

**Successful Response**:
```json
{
    "success": true,
    "data": {}
}
```

**Error Response**:
```json
{
    "success": false,
    "error": "Human-readable error message describing what went wrong",
    "data": {}
}
```

The `data` field contains the response payload for successful requests (object or array) and an empty object for failed requests.

### HTTP Status Code Mapping

**Success Codes**:
- `200 OK`: Successful GET, PUT operations (returns `{"success": true, "data": {...}}`)
- `201 Created`: Successful POST operations (returns `{"success": true, "data": {...}}` with created entity)
- `200 OK`: Successful DELETE operations (returns `{"success": true, "data": {}}`)

**Client Error Codes**:
- `400 Bad Request`: Invalid input data, validation failures, malformed JSON (returns `{"success": false, "error": "...", "data": {}}`)
- `404 Not Found`: Resource does not exist (returns `{"success": false, "error": "...", "data": {}}`)
- `409 Conflict`: Business rule violation (returns `{"success": false, "error": "...", "data": {}}`)
- `415 Unsupported Media Type`: Invalid Content-Type header (returns `{"success": false, "error": "...", "data": {}}`)

**Server Error Codes**:
- `500 Internal Server Error`: Unexpected errors, file I/O failures (returns `{"success": false, "error": "...", "data": {}}`)

### Error Handling Patterns

**Validation Errors**: Return 400 with `{"success": false, "error": "Specific field-level error message", "data": {}}`.

**Resource Not Found**: Return 404 with `{"success": false, "error": "Resource not found message", "data": {}}`.

**Business Rule Violations**: Return 409 with `{"success": false, "error": "Business rule violation message", "data": {}}`.

**File I/O Errors**: Return 500 with `{"success": false, "error": "Generic error message", "data": {}}` (avoid exposing internal file paths or system details).

**Malformed JSON**: Return 400 with `{"success": false, "error": "JSON parsing failure message", "data": {}}`.

### Error Logging

All errors should be logged with:
- Timestamp (ISO 8601 format)
- Request method and path
- Request body (sanitized)
- Error type and message
- Stack trace (for 500 errors)

Logs should be written to a `workshop_api.log` file in the project directory.

### Atomic Operations

To prevent data corruption:
- Write operations should use atomic file writes (write to temp file, then rename)
- File locking should prevent concurrent write conflicts
- Failed operations should not leave partial data in JSON files
- All validation should occur before any file writes

## Testing Strategy

### Dual Testing Approach

The system requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests**: Focus on specific examples, edge cases, and integration points
- Example: Empty workshop list returns empty array
- Example: Malformed JSON returns 400
- Example: File initialization creates empty array structure
- Example: Unsupported Content-Type returns 415
- Example: Internal server error returns 500
- Example: Search with no matches returns empty array
- Edge cases: Boundary values for string lengths, capacity limits
- Integration: API routes correctly call service methods

**Property-Based Tests**: Verify universal properties across all inputs
- Generate random valid/invalid workshop data
- Generate random date ranges and search keywords
- Generate random registration scenarios
- Verify properties hold for all generated inputs

### Property-Based Testing Configuration

**Library Selection**: Use `hypothesis` for Python property-based testing

**Test Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: workshop-management-backend, Property {number}: {property_text}`

**Example Property Test Structure**:

```python
from hypothesis import given, strategies as st
import hypothesis

@given(st.builds(generate_valid_workshop))
@hypothesis.settings(max_examples=100)
def test_workshop_creation_round_trip(workshop_data):
    """
    Feature: workshop-management-backend, Property 1: Workshop Creation Round-Trip
    For any valid workshop data, creating a workshop via POST and then 
    retrieving it via GET should return the same workshop data with an 
    assigned unique ID.
    """
    # Create workshop
    response = client.post('/workshops', json=workshop_data)
    assert response.status_code == 201
    response_json = response.json
    assert response_json['success'] is True
    workshop_id = response_json['data']['id']
    
    # Retrieve workshop
    response = client.get(f'/workshops/{workshop_id}')
    assert response.status_code == 200
    response_json = response.json
    assert response_json['success'] is True
    retrieved = response_json['data']
    
    # Verify data matches (excluding ID which is generated)
    for key in workshop_data:
        assert retrieved[key] == workshop_data[key]
```

### Test Data Generators

**Workshop Generator**:
- Title: 1-200 character strings
- Description: 0-2000 character strings
- Date: Valid ISO 8601 dates
- Time: Valid time strings
- Duration: Positive integers (1-1440 minutes)
- Location: 0-500 character strings
- Capacity: Positive integers (1-1000)
- Instructor: 0-200 character strings
- Delivery_mode: Random choice from ["online", "face-to-face", "hybrid"]

**Challenge Generator**:
- Title: Non-empty strings
- Description: Non-empty strings
- Workshop_id: Valid workshop IDs from created workshops
- Participant_id: Valid email addresses

**Registration Generator**:
- Participant_name: Non-empty strings
- Participant_email: Valid email addresses
- Workshop_id: Valid workshop IDs from created workshops

### Test Organization

```
tests/
├── unit/
│   ├── test_workshop_routes.py
│   ├── test_challenge_routes.py
│   ├── test_registration_routes.py
│   ├── test_validators.py
│   └── test_stores.py
├── property/
│   ├── test_workshop_properties.py
│   ├── test_challenge_properties.py
│   ├── test_registration_properties.py
│   └── test_data_persistence_properties.py
├── integration/
│   └── test_api_integration.py
└── conftest.py  # Shared fixtures and generators
```

### Coverage Goals

- Unit test coverage: 90%+ for all modules
- Property test coverage: All 23 correctness properties implemented
- Integration test coverage: All API endpoints with realistic scenarios
- Edge case coverage: All boundary conditions and error paths

### Testing Best Practices

1. **Isolation**: Each test should clean up data files before and after execution
2. **Independence**: Tests should not depend on execution order
3. **Clarity**: Test names should clearly describe what is being tested
4. **Fast Execution**: Unit tests should run in milliseconds, property tests in seconds
5. **Deterministic**: Tests should produce consistent results (use fixed seeds for randomization when debugging)
6. **Comprehensive**: Cover both happy paths and error conditions

### Continuous Integration

Tests should run automatically on:
- Every commit to version control
- Pull request creation
- Before deployment

CI pipeline should:
- Run all unit tests
- Run all property tests
- Generate coverage reports
- Fail build if coverage drops below threshold
- Fail build if any test fails

