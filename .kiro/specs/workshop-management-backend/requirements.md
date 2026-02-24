# Requirements Document

## Introduction

This document defines the requirements for a Workshop Management Backend system. The system provides a Flask-based REST API that allows organizers to create and manage workshops and for the public to register for these workshops. The system supports workshop creation, challenge management, participant registration, and various query operations. All data is persisted in JSON files within the project directory.

## Glossary

- **Workshop_API**: The Flask-based REST API that handles HTTP requests for workshop management
- **Workshop**: An event with a title, description, date, time, duration, location, capacity, instructor, and delivery_mode
- **Organizer**: A user who creates and hosts workshop events
- **Participant**: A user who registers for workshops and follows along with them
- **Challenge**: A task or exercise associated with a workshop that participants complete
- **Registration**: A record of a participant's enrollment in a workshop
- **Workshop_Store**: The JSON file-based persistence layer that stores and retrieves workshop data
- **Registration_Store**: The JSON file-based persistence layer that stores and retrieves registration data
- **Challenge_Store**: The JSON file-based persistence layer that stores and retrieves challenge data
- **Request_Validator**: The component that validates incoming API request data
- **Workshop_ID**: A unique identifier assigned to each workshop
- **Registration_ID**: A unique identifier assigned to each registration
- **Challenge_ID**: A unique identifier assigned to each challenge
- **Delivery_Mode**: The format in which a workshop is delivered (online, face-to-face, or hybrid)

## Requirements

### Requirement 1: Create Workshop

**User Story:** As an organizer, I want to create a new workshop with all necessary details, so that participants can discover and register for it.

#### Acceptance Criteria

1. WHEN a POST request with valid workshop data is received, THE Workshop_API SHALL create a new workshop and return a 201 status with the workshop ID
2. THE Workshop_API SHALL assign a unique Workshop_ID to each created workshop
3. WHEN a POST request with invalid workshop data is received, THE Workshop_API SHALL return a 400 status with a descriptive error message
4. THE Request_Validator SHALL verify that title, date, time, capacity, and delivery_mode fields are present
5. THE Request_Validator SHALL verify that capacity is a positive integer
6. THE Request_Validator SHALL verify that date follows ISO 8601 format (YYYY-MM-DD)
7. THE Request_Validator SHALL verify that delivery_mode is one of: "online", "face-to-face", or "hybrid"
8. THE Workshop_Store SHALL persist the workshop data to a JSON file

### Requirement 2: Retrieve Workshop by ID

**User Story:** As an organizer, I want to retrieve detailed information about a specific workshop, so that I can view its complete details.

#### Acceptance Criteria

1. WHEN a GET request for an existing Workshop_ID is received, THE Workshop_API SHALL return a 200 status with the complete workshop data
2. WHEN a GET request for a non-existent Workshop_ID is received, THE Workshop_API SHALL return a 404 status with an error message
3. THE Workshop_API SHALL return all workshop fields including title, description, date, time, duration, location, capacity, instructor, and delivery_mode
4. THE Workshop_Store SHALL retrieve the workshop data from the JSON file

### Requirement 3: List All Workshops

**User Story:** As an organizer, I want to retrieve a list of all workshops created, so that I can view and manage all workshops.

#### Acceptance Criteria

1. WHEN a GET request for the workshops collection is received, THE Workshop_API SHALL return a 200 status with an array of all workshops
2. WHEN no workshops exist, THE Workshop_API SHALL return a 200 status with an empty array
3. THE Workshop_API SHALL return workshops in creation order (oldest first)
4. THE Workshop_Store SHALL retrieve all workshop data from the JSON file

### Requirement 4: Update Workshop

**User Story:** As an organizer, I want to update workshop details, so that I can correct information or make changes.

#### Acceptance Criteria

1. WHEN a PUT request with valid workshop data for an existing Workshop_ID is received, THE Workshop_API SHALL update the workshop and return a 200 status
2. WHEN a PUT request for a non-existent Workshop_ID is received, THE Workshop_API SHALL return a 404 status with an error message
3. WHEN a PUT request with invalid workshop data is received, THE Workshop_API SHALL return a 400 status with a descriptive error message
4. THE Request_Validator SHALL apply the same validation rules as workshop creation
5. THE Workshop_Store SHALL persist the updated workshop data to the JSON file

### Requirement 5: Delete Workshop

**User Story:** As an organizer, I want to delete a workshop, so that I can remove cancelled or outdated workshops.

#### Acceptance Criteria

1. WHEN a DELETE request for an existing Workshop_ID is received, THE Workshop_API SHALL remove the workshop and return a 204 status
2. WHEN a DELETE request for a non-existent Workshop_ID is received, THE Workshop_API SHALL return a 404 status with an error message
3. THE Workshop_Store SHALL remove the workshop data permanently from the JSON file

### Requirement 6: Filter Workshops by Date Range

**User Story:** As a user, I want to filter workshops by date range, so that I can find workshops happening within a specific timeframe.

#### Acceptance Criteria

1. WHEN a GET request with start_date and end_date query parameters is received, THE Workshop_API SHALL return workshops within that date range
2. WHEN a GET request with only start_date is provided, THE Workshop_API SHALL return workshops on or after that date
3. WHEN a GET request with only end_date is provided, THE Workshop_API SHALL return workshops on or before that date
4. WHEN invalid date formats are provided, THE Workshop_API SHALL return a 400 status with a descriptive error message
5. THE Workshop_API SHALL return a 200 status with an array of matching workshops

### Requirement 7: Search Workshops by Keyword

**User Story:** As a user, I want to search workshops by keyword, so that I can find workshops matching my interests.

#### Acceptance Criteria

1. WHEN a GET request with a search query parameter is received, THE Workshop_API SHALL return workshops where the keyword matches title or description
2. THE Workshop_API SHALL perform case-insensitive matching
3. THE Workshop_API SHALL return a 200 status with an array of matching workshops
4. WHEN no workshops match the search criteria, THE Workshop_API SHALL return a 200 status with an empty array

### Requirement 8: Handle API Errors

**User Story:** As a developer, I want consistent error handling, so that I can properly handle failures in client applications.

#### Acceptance Criteria

1. WHEN an internal server error occurs, THE Workshop_API SHALL return a 500 status with a generic error message
2. WHEN a malformed JSON request is received, THE Workshop_API SHALL return a 400 status with a descriptive error message
3. THE Workshop_API SHALL log all errors with timestamp and request details
4. THE Workshop_API SHALL return error responses in JSON format with an error field

### Requirement 9: Validate Workshop Data Constraints

**User Story:** As an organizer, I want the system to enforce data quality rules, so that workshop information is consistent and valid.

#### Acceptance Criteria

1. THE Request_Validator SHALL verify that title length is between 1 and 200 characters
2. THE Request_Validator SHALL verify that description length does not exceed 2000 characters
3. THE Request_Validator SHALL verify that duration is a positive integer representing minutes
4. THE Request_Validator SHALL verify that location length does not exceed 500 characters
5. THE Request_Validator SHALL verify that instructor length does not exceed 200 characters
6. THE Request_Validator SHALL verify that delivery_mode is exactly one of: "online", "face-to-face", or "hybrid"
7. WHEN any constraint is violated, THE Workshop_API SHALL return a 400 status with a specific error message indicating which field failed validation

### Requirement 10: Support JSON Request and Response Format

**User Story:** As a developer, I want the API to use JSON format, so that I can easily integrate with modern web and mobile applications.

#### Acceptance Criteria

1. THE Workshop_API SHALL accept request bodies in JSON format
2. THE Workshop_API SHALL return response bodies in JSON format
3. THE Workshop_API SHALL set Content-Type header to application/json for all responses
4. WHEN a request with an unsupported Content-Type is received, THE Workshop_API SHALL return a 415 status with an error message

### Requirement 11: Create Challenge for Workshop

**User Story:** As an organizer, I want to create challenges for each workshop, so that participants have structured tasks to complete.

#### Acceptance Criteria

1. WHEN a POST request with valid challenge data for an existing Workshop_ID is received, THE Workshop_API SHALL create a new challenge and return a 201 status with the challenge ID
2. THE Workshop_API SHALL assign a unique Challenge_ID to each created challenge
3. WHEN a POST request with invalid challenge data is received, THE Workshop_API SHALL return a 400 status with a descriptive error message
4. WHEN a POST request references a non-existent Workshop_ID, THE Workshop_API SHALL return a 404 status with an error message
5. THE Request_Validator SHALL verify that title and description fields are present
6. THE Challenge_Store SHALL persist the challenge data to a JSON file
7. THE Challenge_Store SHALL associate the challenge with the specified Workshop_ID

### Requirement 12: Participant Creates Challenge

**User Story:** As a participant, I want to create one challenge, so that I can contribute to the workshop content.

#### Acceptance Criteria

1. WHEN a POST request with valid challenge data from a participant is received, THE Workshop_API SHALL create a new challenge and return a 201 status with the challenge ID
2. THE Workshop_API SHALL assign a unique Challenge_ID to each created challenge
3. THE Workshop_API SHALL enforce that each participant can create only one challenge
4. WHEN a participant attempts to create more than one challenge, THE Workshop_API SHALL return a 403 status with an error message
5. THE Request_Validator SHALL verify that title, description, and participant identifier fields are present
6. THE Challenge_Store SHALL persist the challenge data to a JSON file

### Requirement 13: Register for Workshop

**User Story:** As a participant, I want to register for a workshop, so that I can attend and participate in it.

#### Acceptance Criteria

1. WHEN a POST request with valid registration data for an existing Workshop_ID is received, THE Workshop_API SHALL create a new registration and return a 201 status with the registration ID
2. THE Workshop_API SHALL assign a unique Registration_ID to each registration
3. WHEN a POST request with invalid registration data is received, THE Workshop_API SHALL return a 400 status with a descriptive error message
4. WHEN a POST request references a non-existent Workshop_ID, THE Workshop_API SHALL return a 404 status with an error message
5. THE Request_Validator SHALL verify that participant name and email fields are present
6. THE Request_Validator SHALL verify that email follows a valid email format
7. THE Registration_Store SHALL persist the registration data to a JSON file
8. THE Registration_Store SHALL associate the registration with the specified Workshop_ID

### Requirement 14: View All Registrations

**User Story:** As an organizer, I want to see all registrations, so that I can track who has signed up for workshops.

#### Acceptance Criteria

1. WHEN a GET request for the registrations collection is received, THE Workshop_API SHALL return a 200 status with an array of all registrations
2. WHEN no registrations exist, THE Workshop_API SHALL return a 200 status with an empty array
3. THE Workshop_API SHALL return registrations with participant details and associated Workshop_ID
4. THE Registration_Store SHALL retrieve all registration data from the JSON file

### Requirement 15: Prevent Duplicate Registrations

**User Story:** As a participant, I want the system to prevent duplicate registrations, so that I don't accidentally register twice for the same workshop.

#### Acceptance Criteria

1. WHEN a registration request is received for a participant already registered for the same workshop, THE Workshop_API SHALL return a 409 status with an error message
2. THE Workshop_API SHALL identify duplicate registrations by matching participant email and Workshop_ID
3. THE Registration_Store SHALL check for existing registrations before persisting new ones

### Requirement 16: Enforce Workshop Capacity

**User Story:** As an organizer, I want the system to enforce workshop capacity limits, so that workshops don't become overbooked.

#### Acceptance Criteria

1. WHEN a registration request is received for a workshop at full capacity, THE Workshop_API SHALL return a 409 status with an error message
2. THE Workshop_API SHALL count existing registrations for the workshop before accepting new registrations
3. THE Workshop_API SHALL compare the registration count against the workshop capacity field
4. THE Registration_Store SHALL retrieve registration count from the JSON file

### Requirement 17: Persist Data in JSON Files

**User Story:** As a developer, I want all data persisted in JSON files within the project directory, so that the system has simple, file-based storage.

#### Acceptance Criteria

1. THE Workshop_Store SHALL store all workshop data in a workshops.json file in the project directory
2. THE Challenge_Store SHALL store all challenge data in a challenges.json file in the project directory
3. THE Registration_Store SHALL store all registration data in a registrations.json file in the project directory
4. WHEN a JSON file does not exist, THE system SHALL create it with an empty array structure
5. THE system SHALL maintain valid JSON format in all data files at all times
6. WHEN a write operation fails, THE system SHALL return a 500 status with an error message
