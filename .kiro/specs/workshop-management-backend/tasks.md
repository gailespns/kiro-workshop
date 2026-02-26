# Implementation Plan: Workshop Management Backend

## Overview

This implementation plan breaks down the Workshop Management Backend into discrete, incremental coding tasks. The system is a Flask-based REST API with JSON file storage that manages workshops, challenges, and registrations. Each task builds on previous work, with testing integrated throughout to catch errors early. All responses follow the standardized format: `{"success": true/false, "data": {}, "error": "..."}`.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create project directory structure (app/, tests/, data/)
  - Create requirements.txt with Flask, pytest, hypothesis
  - Create main application entry point (app.py)
  - Set up basic Flask application with error handlers
  - Configure logging to workshop_api.log
  - _Requirements: 8.3, 10.1, 10.2, 10.3_

- [x] 2. Implement persistence layer (Store classes)
  - [x] 2.1 Implement WorkshopStore class
    - Create stores/workshop_store.py
    - Implement file initialization (create empty JSON array if not exists)
    - Implement create() method with UUID generation and atomic writes
    - Implement get_by_id() method
    - Implement get_all() method
    - Implement update() method with atomic writes
    - Implement delete() method with atomic writes
    - _Requirements: 1.8, 2.4, 3.4, 4.5, 5.3, 17.1, 17.4, 17.5_
  
  - [ ]* 2.2 Write property test for WorkshopStore
    - **Property 1: Workshop Creation Round-Trip**
    - **Validates: Requirements 1.1, 1.2, 1.8, 2.1, 2.3, 2.4**
  
  - [x] 2.3 Implement ChallengeStore class
    - Create stores/challenge_store.py
    - Implement file initialization
    - Implement create() method with UUID generation
    - Implement get_by_participant() method
    - Implement get_all() method
    - _Requirements: 11.6, 12.6, 17.2, 17.4, 17.5_
  
  - [ ]* 2.4 Write property test for ChallengeStore
    - **Property 11: Organizer Challenge Creation Round-Trip**
    - **Validates: Requirements 11.1, 11.2, 11.3, 11.5, 11.6, 11.7**
  
  - [x] 2.5 Implement RegistrationStore class
    - Create stores/registration_store.py
    - Implement file initialization
    - Implement create() method with UUID generation and timestamp
    - Implement get_by_workshop() method
    - Implement get_by_email_and_workshop() method
    - Implement get_all() method
    - _Requirements: 13.7, 13.8, 14.4, 15.3, 16.4, 17.3, 17.4, 17.5_
  
  - [ ]* 2.6 Write property test for RegistrationStore
    - **Property 16: Registration Creation Round-Trip**
    - **Validates: Requirements 13.1, 13.2, 13.3, 13.5, 13.7, 13.8**

- [x] 3. Implement validation layer
  - [x] 3.1 Implement RequestValidator class
    - Create validators/request_validator.py
    - Implement validate_workshop() method
    - Check required fields: title, date, time, capacity, delivery_mode
    - Validate title length (1-200 characters)
    - Validate description length (max 2000 characters)
    - Validate duration is positive integer
    - Validate location length (max 500 characters)
    - Validate instructor length (max 200 characters)
    - Validate capacity is positive integer
    - Validate delivery_mode is one of: online, face-to-face, hybrid
    - Implement validate_date_format() method (ISO 8601: YYYY-MM-DD)
    - _Requirements: 1.4, 1.5, 1.6, 1.7, 4.4, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7_
  
  - [ ]* 3.2 Write property test for workshop validation
    - **Property 2: Workshop Validation Rejects Invalid Data**
    - **Validates: Requirements 1.3, 1.4, 1.5, 1.6, 1.7, 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7**
  
  - [x] 3.3 Implement challenge and registration validation
    - Implement validate_challenge() method in RequestValidator
    - Check required fields: title, description
    - Handle participant_id for participant challenges
    - Implement validate_registration() method
    - Check required fields: participant_name, participant_email
    - Implement validate_email_format() method
    - _Requirements: 11.5, 12.5, 13.5, 13.6_
  
  - [ ]* 3.4 Write property test for email validation
    - **Property 18: Email Validation**
    - **Validates: Requirements 13.6**

- [x] 4. Implement business logic layer (Service classes)
  - [x] 4.1 Implement WorkshopService class
    - Create services/workshop_service.py
    - Implement create_workshop() method
    - Validate input data using RequestValidator
    - Generate unique ID and persist via WorkshopStore
    - Return standardized response: {"success": true, "data": {...}}
    - Handle validation errors: {"success": false, "error": "...", "data": {}}
    - Implement get_workshop() method
    - Return 404 for non-existent workshops: {"success": false, "error": "...", "data": {}}
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2_
  
  - [x] 4.2 Implement workshop list and filtering
    - Implement list_workshops() method in WorkshopService
    - Support start_date and end_date query parameters
    - Implement date range filtering logic
    - Support search query parameter
    - Implement case-insensitive keyword search in title and description
    - Return workshops in creation order (oldest first)
    - _Requirements: 3.1, 3.2, 3.3, 6.1, 6.2, 6.3, 6.4, 6.5, 7.1, 7.2, 7.3, 7.4_
  
  - [ ]* 4.3 Write property test for date range filtering
    - **Property 7: Date Range Filtering Correctness**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.5**
  
  - [ ]* 4.4 Write property test for keyword search
    - **Property 9: Keyword Search Matches Title or Description**
    - **Validates: Requirements 7.1, 7.2, 7.3**
  
  - [x] 4.5 Implement workshop update and delete
    - Implement update_workshop() method in WorkshopService
    - Validate update data using RequestValidator
    - Return 404 for non-existent workshops
    - Implement delete_workshop() method
    - Return 200 with {"success": true, "data": {}} on successful delete
    - Return 404 for non-existent workshops
    - _Requirements: 4.1, 4.2, 4.3, 5.1, 5.2_
  
  - [ ]* 4.6 Write property test for workshop update
    - **Property 5: Workshop Update Round-Trip**
    - **Validates: Requirements 4.1, 4.3, 4.4, 4.5**
  
  - [ ]* 4.7 Write property test for workshop deletion
    - **Property 6: Workshop Deletion Removes Workshop**
    - **Validates: Requirements 5.1, 5.3**

- [x] 5. Checkpoint - Ensure workshop functionality works
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement challenge service
  - [x] 6.1 Implement ChallengeService class
    - Create services/challenge_service.py
    - Implement create_organizer_challenge() method
    - Validate workshop_id exists using WorkshopStore
    - Return 404 if workshop not found
    - Validate challenge data using RequestValidator
    - Generate unique ID and persist via ChallengeStore
    - Return standardized response: {"success": true, "data": {...}}
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_
  
  - [x] 6.2 Implement participant challenge creation
    - Implement create_participant_challenge() method in ChallengeService
    - Validate challenge data using RequestValidator
    - Check if participant already created a challenge using ChallengeStore.get_by_participant()
    - Return 403 if participant already has a challenge: {"success": false, "error": "...", "data": {}}
    - Generate unique ID and persist via ChallengeStore
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_
  
  - [ ]* 6.3 Write property test for participant challenge limit
    - **Property 14: Participant Challenge Limit Enforcement**
    - **Validates: Requirements 12.3, 12.4**
  
  - [ ]* 6.4 Write property test for challenge ID uniqueness
    - **Property 15: All Challenge IDs Are Unique**
    - **Validates: Requirements 11.2, 12.2**

- [x] 7. Implement registration service
  - [x] 7.1 Implement RegistrationService class
    - Create services/registration_service.py
    - Implement create_registration() method
    - Validate workshop_id exists using WorkshopStore
    - Return 404 if workshop not found
    - Validate registration data using RequestValidator
    - Check for duplicate registration using RegistrationStore.get_by_email_and_workshop()
    - Return 409 if already registered: {"success": false, "error": "...", "data": {}}
    - Check workshop capacity using RegistrationStore.get_by_workshop()
    - Return 409 if at capacity: {"success": false, "error": "...", "data": {}}
    - Generate unique ID, add timestamp, and persist via RegistrationStore
    - Return standardized response: {"success": true, "data": {...}}
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 15.1, 15.2, 16.1, 16.2, 16.3_
  
  - [ ]* 7.2 Write property test for duplicate prevention
    - **Property 20: Duplicate Registration Prevention**
    - **Validates: Requirements 15.1, 15.2, 15.3**
  
  - [ ]* 7.3 Write property test for capacity enforcement
    - **Property 21: Workshop Capacity Enforcement**
    - **Validates: Requirements 16.1, 16.2, 16.3, 16.4**
  
  - [x] 7.4 Implement list registrations
    - Implement list_registrations() method in RegistrationService
    - Retrieve all registrations via RegistrationStore
    - Return standardized response: {"success": true, "data": [...]}
    - _Requirements: 14.1, 14.2, 14.3_
  
  - [ ]* 7.5 Write property test for registration list completeness
    - **Property 19: Registration List Completeness**
    - **Validates: Requirements 14.1, 14.3, 14.4**

- [x] 8. Checkpoint - Ensure all services work correctly
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Implement API layer (Flask routes)
  - [x] 9.1 Implement workshop routes
    - Create routes/workshop_routes.py
    - Implement POST /workshops route
    - Extract JSON data from request body
    - Handle malformed JSON with 400 error
    - Call WorkshopService.create_workshop()
    - Return response with appropriate status code
    - Implement GET /workshops route
    - Extract query parameters (start_date, end_date, search)
    - Call WorkshopService.list_workshops()
    - Implement GET /workshops/<id> route
    - Call WorkshopService.get_workshop()
    - Implement PUT /workshops/<id> route
    - Call WorkshopService.update_workshop()
    - Implement DELETE /workshops/<id> route
    - Call WorkshopService.delete_workshop()
    - _Requirements: 1.1, 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 6.1, 6.2, 6.3, 6.4, 6.5, 7.1, 7.2, 7.3, 7.4_
  
  - [x] 9.2 Implement challenge routes
    - Create routes/challenge_routes.py
    - Implement POST /workshops/<workshop_id>/challenges route
    - Call ChallengeService.create_organizer_challenge()
    - Implement POST /challenges route
    - Extract participant_id from request data
    - Call ChallengeService.create_participant_challenge()
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 12.1, 12.2, 12.3, 12.4_
  
  - [x] 9.3 Implement registration routes
    - Create routes/registration_routes.py
    - Implement POST /workshops/<workshop_id>/registrations route
    - Call RegistrationService.create_registration()
    - Implement GET /registrations route
    - Call RegistrationService.list_registrations()
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 14.1, 14.2_
  
  - [x] 9.4 Implement global error handlers
    - Add error handler for 400 Bad Request
    - Add error handler for 404 Not Found
    - Add error handler for 409 Conflict
    - Add error handler for 415 Unsupported Media Type
    - Add error handler for 500 Internal Server Error
    - Ensure all error responses follow format: {"success": false, "error": "...", "data": {}}
    - Log all errors with timestamp, request details, and stack trace
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 10.4_
  
  - [x] 9.5 Add Content-Type validation middleware
    - Create middleware to check Content-Type header for POST/PUT requests
    - Return 415 if Content-Type is not application/json
    - Set Content-Type: application/json for all responses
    - _Requirements: 10.3, 10.4_

- [x] 10. Wire all components together
  - [x] 10.1 Initialize and configure Flask application
    - Create app factory function in app.py
    - Initialize store instances (WorkshopStore, ChallengeStore, RegistrationStore)
    - Initialize validator instance (RequestValidator)
    - Initialize service instances with dependency injection
    - Register all route blueprints
    - Register error handlers
    - Configure logging
    - _Requirements: All requirements_
  
  - [ ]* 10.2 Write integration tests for complete API flows
    - Test complete workshop lifecycle (create, read, update, delete)
    - Test challenge creation by organizer and participant
    - Test registration with capacity and duplicate checks
    - Test filtering and search functionality
    - Test error scenarios across all endpoints
    - _Requirements: All requirements_

- [x] 11. Add comprehensive unit tests
  - [x]* 11.1 Write unit tests for WorkshopStore
    - Test file initialization creates empty array
    - Test create() generates unique IDs
    - Test get_by_id() returns None for non-existent ID
    - Test get_all() returns empty array when no workshops
    - Test update() returns None for non-existent ID
    - Test delete() returns False for non-existent ID
    - Test atomic write operations
  
  - [x]* 11.2 Write unit tests for ChallengeStore
    - Test file initialization
    - Test create() generates unique IDs
    - Test get_by_participant() returns empty list when no challenges
    - Test get_all() returns empty array when no challenges
  
  - [x]* 11.3 Write unit tests for RegistrationStore
    - Test file initialization
    - Test create() generates unique IDs and timestamps
    - Test get_by_workshop() returns empty list when no registrations
    - Test get_by_email_and_workshop() returns None when not found
    - Test get_all() returns empty array when no registrations
  
  - [x]* 11.4 Write unit tests for RequestValidator
    - Test validate_workshop() with missing required fields
    - Test validate_workshop() with invalid field lengths
    - Test validate_workshop() with invalid delivery_mode
    - Test validate_date_format() with various invalid formats
    - Test validate_email_format() with invalid emails
    - Test validate_challenge() with missing fields
    - Test validate_registration() with missing fields
  
  - [x]* 11.5 Write unit tests for WorkshopService
    - Test create_workshop() with invalid data returns 400
    - Test get_workshop() with non-existent ID returns 404
    - Test list_workshops() returns empty array when no workshops
    - Test update_workshop() with non-existent ID returns 404
    - Test delete_workshop() with non-existent ID returns 404
    - Test date filtering with invalid date format returns 400
    - Test search with no matches returns empty array
  
  - [x]* 11.6 Write unit tests for ChallengeService
    - Test create_organizer_challenge() with non-existent workshop returns 404
    - Test create_participant_challenge() with invalid data returns 400
  
  - [x]* 11.7 Write unit tests for RegistrationService
    - Test create_registration() with non-existent workshop returns 404
    - Test create_registration() with invalid email returns 400
    - Test list_registrations() returns empty array when no registrations
  
  - [x]* 11.8 Write unit tests for API routes
    - Test malformed JSON returns 400
    - Test unsupported Content-Type returns 415
    - Test internal server error returns 500
    - Test all routes return Content-Type: application/json
    - Test error logging functionality

- [ ]* 12. Write remaining property-based tests
  - [ ]* 12.1 Write property test for non-existent resource 404
    - **Property 3: Non-Existent Workshop Returns 404**
    - **Validates: Requirements 2.2, 4.2, 5.2**
  
  - [ ]* 12.2 Write property test for workshop list completeness
    - **Property 4: Workshop List Completeness**
    - **Validates: Requirements 3.1, 3.3, 3.4**
  
  - [ ]* 12.3 Write property test for invalid date format
    - **Property 8: Invalid Date Format Rejected**
    - **Validates: Requirements 6.4**
  
  - [ ]* 12.4 Write property test for JSON response format
    - **Property 10: All Responses Are Valid JSON**
    - **Validates: Requirements 8.4, 10.2, 10.3**
  
  - [ ]* 12.5 Write property test for challenge workshop requirement
    - **Property 12: Challenge Requires Existing Workshop**
    - **Validates: Requirements 11.4**
  
  - [ ]* 12.6 Write property test for participant challenge round-trip
    - **Property 13: Participant Challenge Creation Round-Trip**
    - **Validates: Requirements 12.1, 12.5, 12.6**
  
  - [ ]* 12.7 Write property test for registration workshop requirement
    - **Property 17: Registration Requires Existing Workshop**
    - **Validates: Requirements 13.4**
  
  - [ ]* 12.8 Write property test for JSON file validity
    - **Property 22: JSON Files Remain Valid**
    - **Validates: Requirements 17.5**
  
  - [ ]* 12.9 Write property test for entity ID uniqueness
    - **Property 23: All Entity IDs Are Unique**
    - **Validates: Requirements 1.2, 11.2, 12.2, 13.2**

- [x] 13. Final checkpoint - Complete system verification
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP delivery
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples, edge cases, and error conditions
- All responses follow the standardized format: `{"success": true/false, "data": {}, "error": "..."}`
- The implementation uses Python Flask with JSON file storage
- Testing uses pytest for unit tests and hypothesis for property-based tests
