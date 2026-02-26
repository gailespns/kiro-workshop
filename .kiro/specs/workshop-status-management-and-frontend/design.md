# Design Document: Workshop Status Management and Frontend

## Overview

This feature extends the existing Workshop Management Backend with status management capabilities and adds a Vue.js 3 frontend application. The system introduces workshop lifecycle states (pending, ongoing, completed) that control participant access to challenges and registration. The frontend provides a responsive, user-friendly interface for browsing workshops, filtering by status, searching, and registering for workshops.

### Key Design Goals

- **Status-Based Access Control**: Workshop status governs challenge visibility and registration eligibility
- **Flexible Signup Management**: Independent signup control allows organizers to manage registration timing
- **Rich Challenge Content**: Support for HTML content in challenges enables rich formatting
- **Responsive Frontend**: Bootstrap 5-based UI works across desktop and mobile devices
- **Seamless Integration**: CORS-enabled API allows frontend-backend communication
- **Backward Compatibility**: Existing workshops migrate gracefully with default values

### System Boundaries

The system handles:
- Workshop status management (pending, ongoing, completed)
- Signup enable/disable control independent of status
- Challenge visibility based on status and user role
- Registration eligibility validation based on status and signup settings
- Rich HTML content in challenges
- CORS configuration for cross-origin requests
- Vue.js 3 frontend with Bootstrap 5 styling
- Workshop filtering by status
- Text-based search across workshops
- Available spots calculation and display

The system does NOT handle:
- User authentication or session management (role/registration status passed as request parameters)
- Authorization tokens or JWT
- Real-time updates or websockets
- Challenge content editing UI
- Workshop analytics or reporting
- Email notifications
- Payment processing

## Architecture

### High-Level Architecture

The system extends the existing layered architecture with new status management capabilities and adds a frontend layer:

```
┌─────────────────────────────────────────────────────────────┐
│                   Vue.js 3 Frontend                          │
│  - Workshop List Component                                   │
│  - Workshop Details Component                                │
│  - Filter/Search Components                                  │
│  - Bootstrap 5 Styling                                       │
└─────────────────────────────────────────────────────────────┘
                              │
                         CORS-enabled
                         HTTP/JSON API
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Flask Application                        │
│                    (app.py / main.py)                        │
│                    + CORS Configuration                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (Routes)                      │
│  - Workshop Routes (+ status/signup PATCH endpoints)         │
│  - Challenge Routes (+ GET list endpoint)                    │
│  - Registration Routes (+ eligibility checks)                │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Business Logic Layer                       │
│  - WorkshopService (+ status/signup management)              │
│  - ChallengeService (+ visibility control)                   │
│  - RegistrationService (+ eligibility validation)            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Validation Layer                          │
│  - RequestValidator (+ status/signup validation)             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Persistence Layer                          │
│  - WorkshopStore (+ new fields)                              │
│  - ChallengeStore (+ new fields)                             │
│  - RegistrationStore (unchanged)                             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      File System                             │
│  - workshops.json (+ status, signups_enabled)                │
│  - challenges.json (+ title, description, html_content)      │
│  - registrations.json (unchanged)                            │
└─────────────────────────────────────────────────────────────┘
```

### Frontend Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Vue.js 3 App                            │
│                     (Composition API)                        │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────────┐    ┌──────────────┐
│  Components  │    │  State Management│    │  API Service │
│              │    │                  │    │              │
│ - WorkshopList│   │ - Reactive refs  │    │ - HTTP client│
│ - WorkshopCard│   │ - Computed props │    │ - Error      │
│ - WorkshopDetails│ │ - Filters       │    │   handling   │
│ - FilterBar  │    │ - Search state   │    │ - Response   │
│ - SearchBox  │    │                  │    │   parsing    │
└──────────────┘    └──────────────────┘    └──────────────┘
```

### Design Patterns

**Status-Based Access Control**: Challenge visibility and registration eligibility determined by workshop status and user context.

**Independent Signup Control**: Signup flag operates independently from status, allowing fine-grained control over registration timing.

**CORS Middleware**: Flask-CORS extension handles cross-origin requests with appropriate headers.

**Component-Based UI**: Vue.js components encapsulate UI logic and styling for reusability.

**Reactive State Management**: Vue 3 Composition API with reactive refs for efficient state updates.

**API Service Layer**: Centralized HTTP client abstracts API communication from components.

## Components and Interfaces

### Backend API Routes (New/Updated)

#### Workshop Status Management

```python
PATCH  /workshops/<id>/status      # Update workshop status
```

**Request Body**:
```json
{
  "status": "ongoing"
}
```

**Response Examples**:

Success (200):
```json
{
  "success": true,
  "data": {
    "id": "uuid-1",
    "title": "Python Basics",
    "status": "ongoing",
    "signups_enabled": true,
    ...
  }
}
```

Not Found (404):
```json
{
  "success": false,
  "error": "Workshop not found",
  "data": {}
}
```

Invalid Status (400):
```json
{
  "success": false,
  "error": "Invalid status: must be one of pending, ongoing, completed",
  "data": {}
}
```

#### Signup Control

```python
PATCH  /workshops/<id>/signups     # Toggle signup availability
```

**Request Body**:
```json
{
  "signups_enabled": false
}
```

**Response Examples**:

Success (200):
```json
{
  "success": true,
  "data": {
    "id": "uuid-1",
    "title": "Python Basics",
    "status": "pending",
    "signups_enabled": false,
    ...
  }
}
```

Invalid Value (400):
```json
{
  "success": false,
  "error": "signups_enabled must be a boolean",
  "data": {}
}
```

#### Challenge List Endpoint

```python
GET    /workshops/<id>/challenges  # Get challenges with access control
```

**Query Parameters**:
- `user_role` (optional): "organizer" or "participant" (default: "participant")
- `participant_email` (optional): Email of participant for registration check

**Response Examples**:

Success - Organizer (200):
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid-2",
      "workshop_id": "uuid-1",
      "title": "Build a Calculator",
      "description": "Create a simple calculator app",
      "html_content": "<h2>Challenge Details</h2><p>Build a calculator...</p>",
      "created_by": "organizer"
    }
  ]
}
```

Success - Registered Participant during Ongoing (200):
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid-2",
      "workshop_id": "uuid-1",
      "title": "Build a Calculator",
      "description": "Create a simple calculator app",
      "html_content": "<h2>Challenge Details</h2><p>Build a calculator...</p>",
      "created_by": "organizer"
    }
  ]
}
```

Access Denied - Participant during Pending (403):
```json
{
  "success": false,
  "error": "Challenges are not available during pending status",
  "data": {}
}
```

Access Denied - Unregistered Participant during Ongoing (403):
```json
{
  "success": false,
  "error": "Only registered participants can view challenges",
  "data": {}
}
```

Access Denied - Participant during Completed (403):
```json
{
  "success": false,
  "error": "Workshop has ended, challenges are no longer available",
  "data": {}
}
```

#### Updated Workshop Endpoints

Existing GET endpoints now include new fields:

GET /workshops (200):
```json
{
  "success": true,
  "data": [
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
      "delivery_mode": "hybrid",
      "status": "pending",
      "signups_enabled": true
    }
  ]
}
```

#### Updated Registration Endpoint

POST /workshops/<id>/registrations now validates eligibility:

Ineligible - Wrong Status (403):
```json
{
  "success": false,
  "error": "Workshop is not accepting registrations",
  "data": {}
}
```

Ineligible - Signups Disabled (403):
```json
{
  "success": false,
  "error": "Signups are currently disabled",
  "data": {}
}
```

### Backend Service Layer Interfaces (Updated)

#### WorkshopService (Extended)

```python
class WorkshopService:
    # ... existing methods ...
    
    def update_status(self, workshop_id: str, status: str) -> tuple[dict, int]:
        """
        Updates workshop status.
        
        Args:
            workshop_id: Workshop identifier
            status: New status ("pending", "ongoing", or "completed")
        
        Returns:
            (response_dict, status_code)
        """
        pass
    
    def update_signups(self, workshop_id: str, signups_enabled: bool) -> tuple[dict, int]:
        """
        Updates signup availability.
        
        Args:
            workshop_id: Workshop identifier
            signups_enabled: Boolean flag for signup availability
        
        Returns:
            (response_dict, status_code)
        """
        pass
```

#### ChallengeService (Extended)

```python
class ChallengeService:
    # ... existing methods ...
    
    def list_challenges(self, workshop_id: str, user_role: str = "participant",
                       participant_email: str = None) -> tuple[dict, int]:
        """
        Lists challenges for a workshop with access control.
        
        Args:
            workshop_id: Workshop identifier
            user_role: "organizer" or "participant"
            participant_email: Email for registration verification
        
        Returns:
            (response_dict, status_code)
        """
        pass
    
    def _check_challenge_access(self, workshop: dict, user_role: str,
                               participant_email: str) -> tuple[bool, str]:
        """
        Checks if user has access to challenges.
        
        Args:
            workshop: Workshop dictionary with status
            user_role: "organizer" or "participant"
            participant_email: Email for registration verification
        
        Returns:
            (has_access: bool, error_message: str)
        """
        pass
```

#### RegistrationService (Extended)

```python
class RegistrationService:
    # ... existing methods ...
    
    def _check_registration_eligibility(self, workshop: dict) -> tuple[bool, str]:
        """
        Checks if registration is allowed based on status and signup settings.
        
        Args:
            workshop: Workshop dictionary with status and signups_enabled
        
        Returns:
            (is_eligible: bool, error_message: str)
        """
        pass
```

### Validation Layer Interface (Extended)

#### RequestValidator (Extended)

```python
class RequestValidator:
    # Valid workshop statuses
    VALID_STATUSES = {"pending", "ongoing", "completed"}
    
    # ... existing methods ...
    
    def validate_status(self, status: str) -> tuple[bool, list[str]]:
        """
        Validates workshop status value.
        
        Args:
            status: Status string to validate
        
        Returns:
            (is_valid, list of error messages)
        """
        pass
    
    def validate_signups_enabled(self, signups_enabled: any) -> tuple[bool, list[str]]:
        """
        Validates signups_enabled value is boolean.
        
        Args:
            signups_enabled: Value to validate
        
        Returns:
            (is_valid, list of error messages)
        """
        pass
    
    def validate_challenge_extended(self, data: dict) -> tuple[bool, list[str]]:
        """
        Validates challenge data with new fields.
        
        Args:
            data: Challenge data with title, description, html_content
        
        Returns:
            (is_valid, list of error messages)
        """
        pass
```

### Frontend Components

#### WorkshopList Component

**Purpose**: Main container component that displays all workshops with filtering and search.

**Props**: None (fetches data internally)

**State**:
```javascript
{
  workshops: [],           // All workshops from API
  loading: boolean,        // Loading indicator
  error: string | null,    // Error message
  statusFilter: string,    // "all", "pending", "ongoing", "completed"
  searchQuery: string      // Search text
}
```

**Computed**:
```javascript
filteredWorkshops: Workshop[]  // Workshops after applying filters and search
```

**Methods**:
```javascript
fetchWorkshops(): Promise<void>
applyFilters(): Workshop[]
handleStatusFilterChange(status: string): void
handleSearchChange(query: string): void
```

#### WorkshopCard Component

**Purpose**: Displays individual workshop summary in list view.

**Props**:
```javascript
{
  workshop: Workshop,      // Workshop data object
}
```

**Computed**:
```javascript
availableSpots: number     // capacity - registered count
statusBadgeClass: string   // Bootstrap badge class based on status
showRegisterButton: boolean // Based on status and signups_enabled
```

**Methods**:
```javascript
handleViewDetails(): void
handleRegister(): void
```

#### WorkshopDetails Component

**Purpose**: Displays full workshop information and registration form.

**Props**:
```javascript
{
  workshopId: string       // Workshop ID to display
}
```

**State**:
```javascript
{
  workshop: Workshop | null,
  loading: boolean,
  error: string | null,
  registrationForm: {
    participant_name: string,
    participant_email: string
  },
  submitting: boolean,
  registrationError: string | null,
  registrationSuccess: boolean
}
```

**Methods**:
```javascript
fetchWorkshopDetails(): Promise<void>
handleRegisterSubmit(): Promise<void>
handleBackToList(): void
```

#### FilterBar Component

**Purpose**: Status filter controls.

**Props**:
```javascript
{
  currentFilter: string,   // Current selected filter
  onFilterChange: (filter: string) => void
}
```

**Template**:
```html
<div class="btn-group">
  <button class="btn" :class="{'btn-primary': currentFilter === 'all'}">All</button>
  <button class="btn" :class="{'btn-primary': currentFilter === 'pending'}">Pending</button>
  <button class="btn" :class="{'btn-primary': currentFilter === 'ongoing'}">Ongoing</button>
  <button class="btn" :class="{'btn-primary': currentFilter === 'completed'}">Completed</button>
</div>
```

#### SearchBox Component

**Purpose**: Text search input with debouncing.

**Props**:
```javascript
{
  modelValue: string,      // Current search query
  onUpdate: (value: string) => void
}
```

**State**:
```javascript
{
  localValue: string,      // Local input value
  debounceTimer: number | null
}
```

**Methods**:
```javascript
handleInput(event: Event): void  // Debounced input handler
```

### Frontend API Service

```javascript
// api/workshopService.js

class WorkshopService {
  constructor(baseURL) {
    this.baseURL = baseURL;
  }
  
  async getWorkshops() {
    // GET /workshops
    // Returns: Workshop[]
  }
  
  async getWorkshop(id) {
    // GET /workshops/:id
    // Returns: Workshop
  }
  
  async registerForWorkshop(workshopId, registrationData) {
    // POST /workshops/:id/registrations
    // Returns: Registration
  }
  
  async getChallenges(workshopId, userRole, participantEmail) {
    // GET /workshops/:id/challenges
    // Returns: Challenge[]
  }
  
  _handleResponse(response) {
    // Parse JSON and handle errors
  }
  
  _handleError(error) {
    // Format error messages
  }
}
```

### CORS Configuration

```python
# In app/main.py

from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, resources={
        r"/*": {
            "origins": ["http://localhost:5173", "http://localhost:8080"],
            "methods": ["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type"],
            "supports_credentials": False
        }
    })
    
    # ... rest of app configuration
```

## Data Models

### Workshop (Extended)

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
    "delivery_mode": str,   # Enum: "online", "face-to-face", "hybrid"
    "status": str,          # NEW: Enum: "pending", "ongoing", "completed"
    "signups_enabled": bool # NEW: Boolean flag for signup availability
}
```

### Challenge (Extended)

```python
{
    "id": str,              # Unique identifier (UUID)
    "workshop_id": str,     # Reference to workshop (optional for participant challenges)
    "title": str,           # NEW: Challenge title (required)
    "description": str,     # NEW: Challenge description (required)
    "html_content": str,    # NEW: HTML markup for rich content (required)
    "created_by": str,      # "organizer" or participant identifier
    "participant_id": str   # Present only for participant-created challenges
}
```

### Registration (Unchanged)

```python
{
    "id": str,              # Unique identifier (UUID)
    "workshop_id": str,     # Reference to workshop
    "participant_name": str,# Participant's name
    "participant_email": str,# Participant's email (validated format)
    "registered_at": str    # ISO 8601 timestamp
}
```

### Frontend TypeScript Interfaces

```typescript
interface Workshop {
  id: string;
  title: string;
  description?: string;
  date: string;
  time: string;
  duration: number;
  location?: string;
  capacity: number;
  instructor?: string;
  delivery_mode: 'online' | 'face-to-face' | 'hybrid';
  status: 'pending' | 'ongoing' | 'completed';
  signups_enabled: boolean;
}

interface Challenge {
  id: string;
  workshop_id?: string;
  title: string;
  description: string;
  html_content: string;
  created_by: string;
  participant_id?: string;
}

interface Registration {
  id: string;
  workshop_id: string;
  participant_name: string;
  participant_email: string;
  registered_at: string;
}

interface ApiResponse<T> {
  success: boolean;
  data: T;
  error?: string;
}
```

### Validation Rules Summary

**Workshop (New Fields)**:
- `status`: Required on update, must be "pending", "ongoing", or "completed"
- `signups_enabled`: Required on update, must be boolean

**Challenge (New Fields)**:
- `title`: Required, non-empty string
- `description`: Required, non-empty string
- `html_content`: Required, string (can be empty)

### Default Values for Migration

When existing workshops are loaded:
- `status`: Default to "pending" if not present
- `signups_enabled`: Default to `true` if not present

When existing challenges are loaded:
- `title`: Default to "Challenge" if not present
- `description`: Default to empty string if not present
- `html_content`: Default to empty string if not present

### File Storage Structure (Updated)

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
        "delivery_mode": "hybrid",
        "status": "pending",
        "signups_enabled": true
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
        "html_content": "<h2>Challenge Details</h2><p>Build a calculator with basic operations.</p>",
        "created_by": "organizer"
    }
]
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, I identified several areas of redundancy:

**Persistence Redundancies**: Multiple criteria about "SHALL persist to JSON" are subsumed by round-trip properties (create/update then retrieve).

**Response Format Redundancies**: Criteria about HTTP status codes and response formats are covered by the functional behavior they describe.

**Access Control Redundancies**: Multiple criteria about challenge visibility for different roles can be combined into comprehensive properties covering all status/role combinations.

**UI Implementation Details**: Criteria about specific Bootstrap components, CSS classes, and framework usage are not functionally testable properties.

**Inverse Conditions**: When one criterion states "organizers can access" and another states "participants cannot access", these are two sides of the same property.

**Default Value Redundancies**: Criteria about default values for status and signups_enabled can be combined into a single property about workshop creation defaults.

The following properties represent the unique, non-redundant correctness guarantees for the system.

### Backend Properties

#### Property 1: Workshop Status Field Round-Trip

*For any* workshop with a valid status value ("pending", "ongoing", or "completed"), creating or updating the workshop and then retrieving it should return the same status value.

**Validates: Requirements 1.1, 1.4, 2.2, 2.3**

#### Property 2: Workshop Creation Default Values

*For any* newly created workshop, the status field should default to "pending" and the signups_enabled field should default to true.

**Validates: Requirements 1.2, 3.2**

#### Property 3: Invalid Status Rejection

*For any* status value that is not "pending", "ongoing", or "completed", attempting to create or update a workshop with that status should return HTTP 400 with a validation error.

**Validates: Requirements 1.3, 2.5**

#### Property 4: Signups Enabled Field Round-Trip

*For any* workshop with a boolean signups_enabled value, creating or updating the workshop and then retrieving it should return the same signups_enabled value.

**Validates: Requirements 3.1, 3.3, 4.2, 4.3**

#### Property 5: Invalid Signups Enabled Rejection

*For any* non-boolean value for signups_enabled, attempting to update a workshop should return HTTP 400 with a validation error.

**Validates: Requirements 4.5**

#### Property 6: Non-Existent Workshop Returns 404

*For any* non-existent workshop ID, PATCH requests to /workshops/{id}/status or /workshops/{id}/signups should return HTTP 404.

**Validates: Requirements 2.4, 4.4, 10.5**

#### Property 7: Registration Eligibility - Pending and Enabled

*For any* workshop with status="pending" AND signups_enabled=true AND available capacity, registration attempts should succeed with HTTP 201.

**Validates: Requirements 5.1, 5.2**

#### Property 8: Registration Rejection - Wrong Status

*For any* workshop with status="ongoing" OR status="completed", registration attempts should be rejected with HTTP 403 and message "Workshop is not accepting registrations".

**Validates: Requirements 5.3**

#### Property 9: Registration Rejection - Signups Disabled

*For any* workshop with signups_enabled=false (regardless of status), registration attempts should be rejected with HTTP 403 and message "Signups are currently disabled".

**Validates: Requirements 5.4**

#### Property 10: Challenge Fields Round-Trip

*For any* challenge with title, description, and html_content fields, creating the challenge and then retrieving it should return all three fields with the same values.

**Validates: Requirements 6.1, 6.2, 6.3, 6.5**

#### Property 11: Challenge Field Validation

*For any* challenge data with empty title or empty description, attempting to create the challenge should return HTTP 400 with a validation error.

**Validates: Requirements 6.4**

#### Property 12: Challenge Access - Pending Status

*For any* workshop with status="pending", requesting challenges with user_role="organizer" should return HTTP 200 with challenges, while user_role="participant" should return HTTP 403.

**Validates: Requirements 7.1, 7.2, 7.3**

#### Property 13: Challenge Access - Ongoing Status with Registration

*For any* workshop with status="ongoing", requesting challenges with a registered participant_email should return HTTP 200 with challenges, while an unregistered participant_email should return HTTP 403.

**Validates: Requirements 8.1, 8.2, 8.3**

#### Property 14: Challenge Access - Completed Status

*For any* workshop with status="completed", requesting challenges with user_role="participant" should return HTTP 403, while user_role="organizer" should return HTTP 200 with challenges.

**Validates: Requirements 9.1, 9.2**

#### Property 15: Workshop Response Includes New Fields

*For any* workshop retrieved via GET /workshops or GET /workshops/{id}, the response should include both status and signups_enabled fields.

**Validates: Requirements 20.1, 20.2**

#### Property 16: Backward Compatibility with Existing Data

*For any* existing workshop data without status or signups_enabled fields, loading the workshop should apply default values (status="pending", signups_enabled=true) without modifying the stored data until an update occurs.

**Validates: Requirements 20.4, 20.5**

### Frontend Properties

#### Property 17: Status Filter Correctness

*For any* status filter selection ("pending", "ongoing", "completed", or "all"), the displayed workshops should include only workshops matching the selected status (or all workshops for "all" filter).

**Validates: Requirements 14.2, 14.3**

#### Property 18: Search Filter Correctness

*For any* search query string, the displayed workshops should include only workshops where the title or description contains the search text (case-insensitive).

**Validates: Requirements 15.2, 15.3**

#### Property 19: Combined Filter Correctness

*For any* combination of status filter and search query, the displayed workshops should match both the status filter AND the search query.

**Validates: Requirements 15.5**

#### Property 20: Available Spots Calculation

*For any* workshop, the displayed available spots should equal the workshop capacity minus the count of registrations for that workshop.

**Validates: Requirements 16.1, 16.2**

#### Property 21: Registration Button Visibility

*For any* workshop, the registration button should be visible only when status="pending" AND signups_enabled=true.

**Validates: Requirements 17.1, 17.3, 17.4**

#### Property 22: Registration Button Disabled When Full

*For any* workshop where available spots equals zero, the registration button should be disabled.

**Validates: Requirements 17.2**

### Integration Properties

#### Property 23: CORS Headers Present

*For any* API request from a cross-origin source, the response should include Access-Control-Allow-Origin header and support GET, POST, PATCH, DELETE methods.

**Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5**

## Error Handling

### Error Response Strategy

The system maintains the existing standardized JSON response format:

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
    "error": "Human-readable error message",
    "data": {}
}
```

### HTTP Status Code Mapping (Extended)

**Success Codes**:
- `200 OK`: Successful GET, PATCH operations
- `201 Created`: Successful POST operations
- `200 OK`: Successful DELETE operations

**Client Error Codes**:
- `400 Bad Request`: Invalid status value, invalid signups_enabled value, missing challenge fields
- `403 Forbidden`: Registration not allowed (wrong status or signups disabled), challenge access denied
- `404 Not Found`: Workshop not found for status/signup updates, workshop not found for challenge list
- `409 Conflict`: Existing business rule violations (capacity, duplicates)
- `415 Unsupported Media Type`: Invalid Content-Type header

**Server Error Codes**:
- `500 Internal Server Error`: Unexpected errors, file I/O failures

### New Error Scenarios

**Status Update Errors**:
- Invalid status value → 400 with "Invalid status: must be one of pending, ongoing, completed"
- Non-existent workshop → 404 with "Workshop not found"

**Signup Toggle Errors**:
- Non-boolean value → 400 with "signups_enabled must be a boolean"
- Non-existent workshop → 404 with "Workshop not found"

**Registration Eligibility Errors**:
- Wrong status → 403 with "Workshop is not accepting registrations"
- Signups disabled → 403 with "Signups are currently disabled"

**Challenge Access Errors**:
- Participant during pending → 403 with "Challenges are not available during pending status"
- Unregistered during ongoing → 403 with "Only registered participants can view challenges"
- Participant during completed → 403 with "Workshop has ended, challenges are no longer available"
- Non-existent workshop → 404 with "Workshop not found"

**Challenge Validation Errors**:
- Empty title → 400 with "Missing required field: title"
- Empty description → 400 with "Missing required field: description"

### Frontend Error Handling

**Network Errors**: Display "Unable to connect to server" in Bootstrap alert component with dismiss button.

**API Errors (4xx/5xx)**: Extract error message from API response `error` field and display in Bootstrap alert component.

**Loading States**: Show Bootstrap spinner while API requests are in progress.

**Retry Mechanism**: Provide "Retry" button in error alerts to re-attempt failed operations.

### Error Logging

Maintain existing error logging strategy:
- Log all errors to `workshop_api.log`
- Include timestamp, request method, path, error message, and stack trace
- Sanitize request bodies to remove sensitive data
- Log CORS-related errors for debugging cross-origin issues

## Testing Strategy

### Dual Testing Approach

The system requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests**: Focus on specific examples, edge cases, and UI interactions
- Example: PATCH /workshops/{id}/status endpoint exists and accepts status field
- Example: GET /workshops/{id}/challenges endpoint exists
- Example: CORS headers are present in responses
- Example: Frontend displays loading indicator during API calls
- Example: Frontend displays error messages for failed requests
- Example: Status badges use correct colors (pending=blue, ongoing=green, completed=gray)
- Example: Workshop details view shows all fields
- Example: Available spots displays "Full" when capacity is reached
- Edge cases: Empty workshop list, no search results, network timeouts
- Integration: Frontend components correctly call API service methods

**Property-Based Tests**: Verify universal properties across all inputs
- Generate random workshop data with various status and signups_enabled values
- Generate random challenge data with title, description, html_content
- Generate random user roles and registration states
- Generate random filter combinations and search queries
- Verify properties hold for all generated inputs

### Property-Based Testing Configuration

**Backend Library**: Use `hypothesis` for Python property-based testing

**Frontend Library**: Use `fast-check` for JavaScript/TypeScript property-based testing

**Test Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: workshop-status-management-and-frontend, Property {number}: {property_text}`

**Example Backend Property Test**:

```python
from hypothesis import given, strategies as st
import hypothesis

@given(
    st.builds(generate_valid_workshop),
    st.sampled_from(["pending", "ongoing", "completed"])
)
@hypothesis.settings(max_examples=100)
def test_workshop_status_round_trip(workshop_data, status):
    """
    Feature: workshop-status-management-and-frontend, Property 1: Workshop Status Field Round-Trip
    For any workshop with a valid status value, creating or updating the workshop 
    and then retrieving it should return the same status value.
    """
    # Create workshop
    response = client.post('/workshops', json=workshop_data)
    workshop_id = response.json['data']['id']
    
    # Update status
    response = client.patch(f'/workshops/{workshop_id}/status', json={"status": status})
    assert response.status_code == 200
    
    # Retrieve and verify
    response = client.get(f'/workshops/{workshop_id}')
    assert response.json['data']['status'] == status
```

**Example Frontend Property Test**:

```javascript
import fc from 'fast-check';

test('Property 17: Status Filter Correctness', () => {
  fc.assert(
    fc.property(
      fc.array(workshopArbitrary()),
      fc.constantFrom('pending', 'ongoing', 'completed', 'all'),
      (workshops, filter) => {
        // Feature: workshop-status-management-and-frontend, Property 17
        const filtered = applyStatusFilter(workshops, filter);
        
        if (filter === 'all') {
          expect(filtered).toEqual(workshops);
        } else {
          expect(filtered.every(w => w.status === filter)).toBe(true);
        }
      }
    ),
    { numRuns: 100 }
  );
});
```

### Test Data Generators

**Workshop Generator (Extended)**:
- All existing fields from base system
- Status: Random choice from ["pending", "ongoing", "completed"]
- Signups_enabled: Random boolean

**Challenge Generator (Extended)**:
- Title: Non-empty strings (1-200 characters)
- Description: Non-empty strings (1-2000 characters)
- Html_content: Valid HTML strings (including empty)
- Workshop_id: Valid workshop IDs from created workshops
- Created_by: "organizer" or participant identifiers

**User Context Generator**:
- User_role: "organizer" or "participant"
- Participant_email: Valid email addresses
- Registration_status: Boolean (registered or not)

**Filter State Generator**:
- Status_filter: "all", "pending", "ongoing", "completed"
- Search_query: Random strings (including empty)

### Test Organization

```
tests/
├── backend/
│   ├── unit/
│   │   ├── test_workshop_status_routes.py
│   │   ├── test_signup_routes.py
│   │   ├── test_challenge_list_routes.py
│   │   ├── test_status_validators.py
│   │   └── test_cors_config.py
│   ├── property/
│   │   ├── test_status_properties.py
│   │   ├── test_signup_properties.py
│   │   ├── test_registration_eligibility_properties.py
│   │   ├── test_challenge_access_properties.py
│   │   └── test_backward_compatibility_properties.py
│   └── integration/
│       └── test_status_management_integration.py
├── frontend/
│   ├── unit/
│   │   ├── WorkshopList.test.js
│   │   ├── WorkshopCard.test.js
│   │   ├── WorkshopDetails.test.js
│   │   ├── FilterBar.test.js
│   │   └── SearchBox.test.js
│   ├── property/
│   │   ├── filterProperties.test.js
│   │   ├── searchProperties.test.js
│   │   └── availableSpotsProperties.test.js
│   └── integration/
│       └── workshopFlow.test.js
└── e2e/
    ├── statusManagement.test.js
    ├── challengeAccess.test.js
    └── registrationFlow.test.js
```

### Coverage Goals

- Backend unit test coverage: 90%+ for all modules
- Backend property test coverage: All 16 backend properties implemented
- Frontend unit test coverage: 85%+ for all components
- Frontend property test coverage: All 6 frontend properties implemented
- Integration test coverage: All critical user flows
- E2E test coverage: Complete status lifecycle and challenge access scenarios

### Testing Best Practices

1. **Isolation**: Each test should reset database/storage state before and after execution
2. **Independence**: Tests should not depend on execution order
3. **Clarity**: Test names should clearly describe what is being tested
4. **Fast Execution**: Unit tests should run in milliseconds, property tests in seconds
5. **Deterministic**: Tests should produce consistent results
6. **Comprehensive**: Cover both happy paths and error conditions
7. **Frontend Mocking**: Mock API calls in frontend unit tests, use real API in integration tests
8. **CORS Testing**: Test CORS headers with actual cross-origin requests in integration tests

### Continuous Integration

Tests should run automatically on:
- Every commit to version control
- Pull request creation
- Before deployment

CI pipeline should:
- Run all backend unit and property tests
- Run all frontend unit and property tests
- Run integration tests
- Run E2E tests
- Generate coverage reports
- Fail build if coverage drops below threshold
- Fail build if any test fails
- Deploy frontend and backend together

### Manual Testing Checklist

**Status Management**:
- [ ] Create workshop and verify default status is "pending"
- [ ] Update status to "ongoing" and verify in UI
- [ ] Update status to "completed" and verify in UI
- [ ] Attempt invalid status and verify error message

**Signup Control**:
- [ ] Create workshop and verify signups are enabled by default
- [ ] Disable signups and verify registration button disappears
- [ ] Enable signups and verify registration button reappears

**Challenge Access**:
- [ ] As organizer, view challenges during pending status
- [ ] As participant, verify challenges are hidden during pending status
- [ ] Register for workshop, verify challenges appear during ongoing status
- [ ] As unregistered user, verify challenges are hidden during ongoing status
- [ ] As participant, verify challenges are hidden during completed status
- [ ] As organizer, view challenges during completed status

**Frontend Filtering**:
- [ ] Filter by "pending" and verify only pending workshops shown
- [ ] Filter by "ongoing" and verify only ongoing workshops shown
- [ ] Filter by "completed" and verify only completed workshops shown
- [ ] Filter by "all" and verify all workshops shown

**Frontend Search**:
- [ ] Search by title keyword and verify results
- [ ] Search by description keyword and verify results
- [ ] Search with no matches and verify empty state
- [ ] Combine search with status filter and verify both applied

**Registration Flow**:
- [ ] Register for pending workshop with signups enabled
- [ ] Attempt to register for ongoing workshop and verify error
- [ ] Attempt to register for workshop with signups disabled and verify error
- [ ] Verify available spots decrease after registration
- [ ] Verify "Full" displayed when capacity reached

**Error Handling**:
- [ ] Stop backend and verify "Unable to connect to server" message
- [ ] Trigger 404 error and verify error message displayed
- [ ] Trigger 403 error and verify error message displayed
- [ ] Dismiss error message and verify it disappears
- [ ] Retry after error and verify operation re-attempted

**CORS**:
- [ ] Verify frontend can make requests to backend from different origin
- [ ] Verify preflight OPTIONS requests succeed
- [ ] Verify all HTTP methods work cross-origin

**Backward Compatibility**:
- [ ] Load existing workshop data without new fields
- [ ] Verify default values applied (status="pending", signups_enabled=true)
- [ ] Update workshop and verify new fields persisted

