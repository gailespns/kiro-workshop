# Requirements Document

## Introduction

This feature extends the existing Workshop Management Backend API with workshop status management capabilities and adds a Vue.js frontend application. The status management system controls workshop lifecycle states (pending, ongoing, completed) and governs participant access to challenges and registration. The frontend provides a user-friendly interface for browsing and interacting with workshops.

## Glossary

- **Workshop_Service**: Backend service managing workshop lifecycle and status transitions
- **Challenge_Service**: Backend service managing challenge visibility and access control
- **Registration_Service**: Backend service managing participant registration with status-based rules
- **API**: RESTful HTTP interface exposing workshop management endpoints
- **Frontend_Application**: Vue.js 3 single-page application with Bootstrap 5 styling
- **Organizer**: User role with permissions to create workshops, manage status, and control signups
- **Participant**: User role that can register for workshops and view challenges based on status
- **Workshop_Status**: Enumerated state of a workshop (pending, ongoing, completed)
- **Signups_Enabled_Flag**: Boolean field controlling whether registration is allowed
- **Challenge_Visibility**: Access control rules determining who can view challenges
- **CORS_Handler**: Cross-Origin Resource Sharing configuration for frontend-backend communication
- **Status_Transition**: Change from one workshop status to another
- **Registration_Eligibility**: Conditions under which a participant can register for a workshop

## Requirements

### Requirement 1: Workshop Status Field

**User Story:** As an organizer, I want workshops to have a status field, so that I can control the workshop lifecycle and participant access.

#### Acceptance Criteria

1. THE Workshop_Service SHALL store a workshop_status field for each workshop with values "pending", "ongoing", or "completed"
2. WHEN a workshop is created, THE Workshop_Service SHALL set the workshop_status to "pending"
3. THE API SHALL validate that workshop_status values are one of "pending", "ongoing", or "completed"
4. THE Workshop_Service SHALL persist workshop_status to the JSON storage file

### Requirement 2: Workshop Status Updates

**User Story:** As an organizer, I want to update workshop status, so that I can transition workshops through their lifecycle.

#### Acceptance Criteria

1. THE API SHALL expose a PATCH endpoint at /workshops/{id}/status accepting a status field
2. WHEN an organizer requests a status update, THE Workshop_Service SHALL update the workshop_status field
3. THE API SHALL return HTTP 200 with the updated workshop data when status update succeeds
4. IF the workshop does not exist, THEN THE API SHALL return HTTP 404 with an error message
5. IF the status value is invalid, THEN THE API SHALL return HTTP 400 with a validation error message

### Requirement 3: Signup Control Field

**User Story:** As an organizer, I want to enable or disable signups independently of status, so that I can control registration timing precisely.

#### Acceptance Criteria

1. THE Workshop_Service SHALL store a signups_enabled field for each workshop as a boolean value
2. WHEN a workshop is created, THE Workshop_Service SHALL set signups_enabled to true
3. THE Workshop_Service SHALL persist signups_enabled to the JSON storage file

### Requirement 4: Signup Control Updates

**User Story:** As an organizer, I want to toggle signup availability, so that I can control when participants can register.

#### Acceptance Criteria

1. THE API SHALL expose a PATCH endpoint at /workshops/{id}/signups accepting a signups_enabled field
2. WHEN an organizer requests a signup toggle, THE Workshop_Service SHALL update the signups_enabled field
3. THE API SHALL return HTTP 200 with the updated workshop data when signup toggle succeeds
4. IF the workshop does not exist, THEN THE API SHALL return HTTP 404 with an error message
5. IF the signups_enabled value is not a boolean, THEN THE API SHALL return HTTP 400 with a validation error message

### Requirement 5: Registration Eligibility Rules

**User Story:** As a participant, I want registration to be controlled by workshop status and signup settings, so that I can only register when appropriate.

#### Acceptance Criteria

1. WHEN a participant attempts registration, THE Registration_Service SHALL check both workshop_status and signups_enabled
2. IF workshop_status is "pending" AND signups_enabled is true, THEN THE Registration_Service SHALL allow registration
3. IF workshop_status is not "pending", THEN THE Registration_Service SHALL reject registration with HTTP 403 and message "Workshop is not accepting registrations"
4. IF signups_enabled is false, THEN THE Registration_Service SHALL reject registration with HTTP 403 and message "Signups are currently disabled"
5. THE Registration_Service SHALL continue to enforce capacity limits for eligible registrations

### Requirement 6: Challenge Content Fields

**User Story:** As an organizer, I want challenges to have title, description, and HTML content, so that I can provide rich challenge information.

#### Acceptance Criteria

1. THE Challenge_Service SHALL store a title field for each challenge as a string
2. THE Challenge_Service SHALL store a description field for each challenge as a string
3. THE Challenge_Service SHALL store an html_content field for each challenge as a string containing HTML markup
4. THE API SHALL validate that title and description are non-empty strings
5. THE Challenge_Service SHALL persist all challenge fields to the JSON storage file

### Requirement 7: Challenge Visibility for Pending Workshops

**User Story:** As an organizer, I want challenges hidden from participants during pending status, so that I can prepare content before the workshop starts.

#### Acceptance Criteria

1. WHILE workshop_status is "pending", THE Challenge_Service SHALL return challenges only to organizers
2. WHILE workshop_status is "pending", THE API SHALL return HTTP 403 when participants request challenges
3. WHILE workshop_status is "pending", THE API SHALL return the full challenge list including html_content to organizers

### Requirement 8: Challenge Visibility for Ongoing Workshops

**User Story:** As a registered participant, I want to view challenges during ongoing workshops, so that I can work on them.

#### Acceptance Criteria

1. WHILE workshop_status is "ongoing", THE Challenge_Service SHALL return challenges to registered participants
2. WHILE workshop_status is "ongoing", THE API SHALL return HTTP 403 when unregistered users request challenges
3. WHILE workshop_status is "ongoing", THE Challenge_Service SHALL include title, description, and html_content in the response

### Requirement 9: Challenge Visibility for Completed Workshops

**User Story:** As a participant, I want challenges hidden after workshop completion, so that the workshop has a clear end state.

#### Acceptance Criteria

1. WHILE workshop_status is "completed", THE Challenge_Service SHALL return HTTP 403 when participants request challenges
2. WHILE workshop_status is "completed", THE Challenge_Service SHALL return challenges only to organizers
3. WHILE workshop_status is "completed", THE API SHALL include a message "Workshop has ended, challenges are no longer available"

### Requirement 10: Challenge List Endpoint

**User Story:** As a user, I want to retrieve challenges for a workshop, so that I can view available challenges based on my access level.

#### Acceptance Criteria

1. THE API SHALL expose a GET endpoint at /workshops/{id}/challenges
2. WHEN a request is received, THE Challenge_Service SHALL verify the user's role and workshop registration status
3. THE Challenge_Service SHALL apply visibility rules based on workshop_status, user role, and registration status
4. THE API SHALL return HTTP 200 with a JSON array of challenges when access is granted
5. IF the workshop does not exist, THEN THE API SHALL return HTTP 404 with an error message

### Requirement 11: CORS Configuration

**User Story:** As a frontend developer, I want CORS enabled on the API, so that the Vue.js application can communicate with the backend.

#### Acceptance Criteria

1. THE CORS_Handler SHALL allow cross-origin requests from the frontend application
2. THE CORS_Handler SHALL include Access-Control-Allow-Origin header in responses
3. THE CORS_Handler SHALL allow HTTP methods GET, POST, PATCH, DELETE
4. THE CORS_Handler SHALL allow Content-Type and Authorization headers
5. THE API SHALL respond to OPTIONS preflight requests with appropriate CORS headers

### Requirement 12: Frontend Workshop List Display

**User Story:** As a user, I want to see a list of all workshops, so that I can browse available workshops.

#### Acceptance Criteria

1. WHEN the Frontend_Application loads, THE Frontend_Application SHALL fetch workshops from GET /workshops
2. THE Frontend_Application SHALL display each workshop with title, description, date, time, location, capacity, and status
3. THE Frontend_Application SHALL use Bootstrap 5 grid system for responsive layout
4. THE Frontend_Application SHALL display a loading indicator while fetching data
5. IF the API request fails, THEN THE Frontend_Application SHALL display an error message

### Requirement 13: Workshop Status Visual Indicators

**User Story:** As a user, I want visual indicators for workshop status, so that I can quickly identify workshop states.

#### Acceptance Criteria

1. WHEN displaying workshops, THE Frontend_Application SHALL show status badges using Bootstrap badge components
2. THE Frontend_Application SHALL use distinct colors for each status: pending (blue), ongoing (green), completed (gray)
3. THE Frontend_Application SHALL display the status text in the badge

### Requirement 14: Workshop Filtering

**User Story:** As a user, I want to filter workshops by status, so that I can find workshops in specific states.

#### Acceptance Criteria

1. THE Frontend_Application SHALL provide filter controls for "pending", "ongoing", "completed", and "all" statuses
2. WHEN a filter is selected, THE Frontend_Application SHALL display only workshops matching the selected status
3. THE Frontend_Application SHALL show all workshops when "all" filter is selected
4. THE Frontend_Application SHALL update the display without reloading the page

### Requirement 15: Workshop Search

**User Story:** As a user, I want to search workshops by text, so that I can find specific workshops quickly.

#### Acceptance Criteria

1. THE Frontend_Application SHALL provide a search input field
2. WHEN text is entered, THE Frontend_Application SHALL filter workshops where title or description contains the search text
3. THE Frontend_Application SHALL perform case-insensitive matching
4. THE Frontend_Application SHALL update results as the user types
5. THE Frontend_Application SHALL combine search with status filters when both are active

### Requirement 16: Available Spots Display

**User Story:** As a user, I want to see available spots for workshops, so that I know if I can register.

#### Acceptance Criteria

1. THE Frontend_Application SHALL calculate available spots as capacity minus registered participant count
2. THE Frontend_Application SHALL display available spots for each workshop
3. WHEN available spots reach zero, THE Frontend_Application SHALL display "Full" instead of a number
4. THE Frontend_Application SHALL update the display when workshop data changes

### Requirement 17: Registration Button Display

**User Story:** As a participant, I want to see a registration button only when registration is allowed, so that I know when I can sign up.

#### Acceptance Criteria

1. THE Frontend_Application SHALL display a registration button only when workshop_status is "pending" AND signups_enabled is true
2. THE Frontend_Application SHALL disable the registration button when the workshop is full
3. THE Frontend_Application SHALL hide the registration button when workshop_status is "ongoing" or "completed"
4. THE Frontend_Application SHALL hide the registration button when signups_enabled is false

### Requirement 18: Workshop Details View

**User Story:** As a user, I want to view detailed information about a workshop, so that I can learn more before registering.

#### Acceptance Criteria

1. WHEN a user clicks on a workshop, THE Frontend_Application SHALL display detailed workshop information
2. THE Frontend_Application SHALL show all workshop fields including title, description, date, time, location, capacity, status, and available spots
3. THE Frontend_Application SHALL provide a way to return to the workshop list
4. THE Frontend_Application SHALL display the registration button in the details view based on eligibility rules

### Requirement 19: Frontend Error Handling

**User Story:** As a user, I want clear error messages when something goes wrong, so that I understand what happened.

#### Acceptance Criteria

1. IF an API request fails with a network error, THEN THE Frontend_Application SHALL display "Unable to connect to server"
2. IF an API request returns HTTP 4xx or 5xx, THEN THE Frontend_Application SHALL display the error message from the API response
3. THE Frontend_Application SHALL use Bootstrap alert components for error messages
4. THE Frontend_Application SHALL provide a way to dismiss error messages
5. THE Frontend_Application SHALL allow retry after errors

### Requirement 20: Existing Endpoint Updates

**User Story:** As a developer, I want existing endpoints to respect status and signup rules, so that the system behaves consistently.

#### Acceptance Criteria

1. THE API SHALL include workshop_status and signups_enabled in GET /workshops responses
2. THE API SHALL include workshop_status and signups_enabled in GET /workshops/{id} responses
3. THE Registration_Service SHALL apply registration eligibility rules to POST /workshops/{id}/register
4. THE Workshop_Service SHALL maintain backward compatibility with existing workshop data
5. THE Workshop_Service SHALL migrate existing workshops to include default values for new fields
