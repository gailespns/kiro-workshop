# Implementation Plan: Workshop Status Management and Frontend

## Overview

This implementation extends the existing Workshop Management Backend with status management capabilities (pending, ongoing, completed) and adds a Vue.js 3 frontend application. The backend changes include new fields, validation, access control, and CORS configuration. The frontend provides a responsive interface for browsing, filtering, searching, and registering for workshops.

## Tasks

- [x] 1. Update backend data models and stores for new fields
  - [x] 1.1 Add status and signups_enabled fields to Workshop model
    - Update WorkshopStore to handle status field (default: "pending")
    - Update WorkshopStore to handle signups_enabled field (default: true)
    - Implement backward compatibility for existing workshops without new fields
    - _Requirements: 1.1, 1.2, 1.4, 3.1, 3.2, 3.3, 20.4, 20.5_
  
  - [ ]* 1.2 Write property test for workshop status round-trip
    - **Property 1: Workshop Status Field Round-Trip**
    - **Validates: Requirements 1.1, 1.4, 2.2, 2.3**
  
  - [ ]* 1.3 Write property test for workshop creation defaults
    - **Property 2: Workshop Creation Default Values**
    - **Validates: Requirements 1.2, 3.2**
  
  - [ ]* 1.4 Write property test for backward compatibility
    - **Property 16: Backward Compatibility with Existing Data**
    - **Validates: Requirements 20.4, 20.5**
  
  - [x] 1.5 Add title, description, and html_content fields to Challenge model
    - Update ChallengeStore to handle title field (required, non-empty)
    - Update ChallengeStore to handle description field (required, non-empty)
    - Update ChallengeStore to handle html_content field (required, can be empty)
    - Implement default values for existing challenges
    - _Requirements: 6.1, 6.2, 6.3, 6.5_
  
  - [ ]* 1.6 Write property test for challenge fields round-trip
    - **Property 10: Challenge Fields Round-Trip**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.5**

- [x] 2. Add validation for new fields
  - [x] 2.1 Implement status validation in RequestValidator
    - Add VALID_STATUSES constant with ["pending", "ongoing", "completed"]
    - Implement validate_status() method
    - Return validation errors for invalid status values
    - _Requirements: 1.3, 2.5_
  
  - [ ]* 2.2 Write property test for invalid status rejection
    - **Property 3: Invalid Status Rejection**
    - **Validates: Requirements 1.3, 2.5**
  
  - [x] 2.3 Implement signups_enabled validation in RequestValidator
    - Implement validate_signups_enabled() method
    - Verify value is boolean type
    - Return validation errors for non-boolean values
    - _Requirements: 4.5_
  
  - [ ]* 2.4 Write property test for invalid signups_enabled rejection
    - **Property 5: Invalid Signups Enabled Rejection**
    - **Validates: Requirements 4.5**
  
  - [x] 2.5 Implement challenge field validation in RequestValidator
    - Extend validate_challenge() to check title is non-empty
    - Extend validate_challenge() to check description is non-empty
    - Allow html_content to be empty string
    - _Requirements: 6.4_
  
  - [ ]* 2.6 Write property test for challenge field validation
    - **Property 11: Challenge Field Validation**
    - **Validates: Requirements 6.4**

- [x] 3. Implement workshop status update endpoint
  - [x] 3.1 Add PATCH /workshops/{id}/status route
    - Create route handler in workshop_routes.py
    - Extract status from request body
    - Call RequestValidator.validate_status()
    - Call WorkshopService.update_status()
    - Return 200 with updated workshop or appropriate error code
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ]* 3.2 Write unit tests for status update endpoint
    - Test successful status update returns 200
    - Test non-existent workshop returns 404
    - Test invalid status returns 400
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [x] 3.3 Implement WorkshopService.update_status() method
    - Retrieve workshop by ID
    - Return 404 if workshop not found
    - Update status field
    - Persist to storage
    - Return updated workshop data
    - _Requirements: 2.2, 2.3, 2.4_
  
  - [ ]* 3.4 Write property test for non-existent workshop 404
    - **Property 6: Non-Existent Workshop Returns 404** (status endpoint)
    - **Validates: Requirements 2.4, 10.5**

- [x] 4. Implement signup toggle endpoint
  - [x] 4.1 Add PATCH /workshops/{id}/signups route
    - Create route handler in workshop_routes.py
    - Extract signups_enabled from request body
    - Call RequestValidator.validate_signups_enabled()
    - Call WorkshopService.update_signups()
    - Return 200 with updated workshop or appropriate error code
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [x]* 4.2 Write unit tests for signup toggle endpoint
    - Test successful signup toggle returns 200
    - Test non-existent workshop returns 404
    - Test non-boolean value returns 400
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [x] 4.3 Implement WorkshopService.update_signups() method
    - Retrieve workshop by ID
    - Return 404 if workshop not found
    - Update signups_enabled field
    - Persist to storage
    - Return updated workshop data
    - _Requirements: 4.2, 4.3, 4.4_
  
  - [ ]* 4.4 Write property test for signups_enabled round-trip
    - **Property 4: Signups Enabled Field Round-Trip**
    - **Validates: Requirements 3.1, 3.3, 4.2, 4.3**

- [x] 5. Checkpoint - Ensure all backend tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Update existing workshop endpoints to include new fields
  - [x] 6.1 Update GET /workshops response to include status and signups_enabled
    - Modify workshop_routes.py GET /workshops handler
    - Ensure WorkshopStore returns new fields
    - _Requirements: 20.1_
  
  - [x] 6.2 Update GET /workshops/{id} response to include status and signups_enabled
    - Modify workshop_routes.py GET /workshops/{id} handler
    - Ensure WorkshopStore returns new fields
    - _Requirements: 20.2_
  
  - [ ]* 6.3 Write property test for workshop response includes new fields
    - **Property 15: Workshop Response Includes New Fields**
    - **Validates: Requirements 20.1, 20.2**

- [x] 7. Implement registration eligibility checks
  - [x] 7.1 Add eligibility check to RegistrationService
    - Implement _check_registration_eligibility() method
    - Check workshop status is "pending"
    - Check signups_enabled is true
    - Return (is_eligible, error_message) tuple
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [x] 7.2 Update RegistrationService.create_registration() to use eligibility check
    - Call _check_registration_eligibility() before creating registration
    - Return 403 with appropriate error message if not eligible
    - Continue with existing capacity checks for eligible registrations
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 20.3_
  
  - [ ]* 7.3 Write property test for registration eligibility - pending and enabled
    - **Property 7: Registration Eligibility - Pending and Enabled**
    - **Validates: Requirements 5.1, 5.2**
  
  - [ ]* 7.4 Write property test for registration rejection - wrong status
    - **Property 8: Registration Rejection - Wrong Status**
    - **Validates: Requirements 5.3**
  
  - [ ]* 7.5 Write property test for registration rejection - signups disabled
    - **Property 9: Registration Rejection - Signups Disabled**
    - **Validates: Requirements 5.4**

- [x] 8. Implement challenge list endpoint with access control
  - [x] 8.1 Add GET /workshops/{id}/challenges route
    - Create route handler in challenge_routes.py (or workshop_routes.py)
    - Extract user_role and participant_email from query parameters
    - Call ChallengeService.list_challenges()
    - Return 200 with challenges or appropriate error code
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5_
  
  - [x] 8.2 Implement ChallengeService.list_challenges() method
    - Retrieve workshop by ID
    - Return 404 if workshop not found
    - Call _check_challenge_access() to verify access
    - Return 403 with error message if access denied
    - Retrieve and return challenges for workshop
    - _Requirements: 10.2, 10.3, 10.4, 10.5_
  
  - [x] 8.3 Implement ChallengeService._check_challenge_access() method
    - If user_role is "organizer", return (True, "")
    - If workshop status is "pending", return (False, "Challenges are not available during pending status")
    - If workshop status is "completed", return (False, "Workshop has ended, challenges are no longer available")
    - If workshop status is "ongoing", check registration status
    - If participant is registered, return (True, "")
    - If participant is not registered, return (False, "Only registered participants can view challenges")
    - _Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 9.1, 9.2, 9.3_
  
  - [ ]* 8.4 Write property test for challenge access - pending status
    - **Property 12: Challenge Access - Pending Status**
    - **Validates: Requirements 7.1, 7.2, 7.3**
  
  - [ ]* 8.5 Write property test for challenge access - ongoing status with registration
    - **Property 13: Challenge Access - Ongoing Status with Registration**
    - **Validates: Requirements 8.1, 8.2, 8.3**
  
  - [ ]* 8.6 Write property test for challenge access - completed status
    - **Property 14: Challenge Access - Completed Status**
    - **Validates: Requirements 9.1, 9.2**
  
  - [ ]* 8.7 Write unit tests for challenge list endpoint
    - Test organizer can access challenges in all statuses
    - Test participant cannot access during pending
    - Test registered participant can access during ongoing
    - Test unregistered participant cannot access during ongoing
    - Test participant cannot access during completed
    - Test non-existent workshop returns 404
    - _Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 9.1, 9.2, 9.3, 10.1, 10.2, 10.3, 10.4, 10.5_

- [x] 9. Add CORS configuration
  - [x] 9.1 Install flask-cors package
    - Add flask-cors to requirements.txt
    - _Requirements: 11.1_
  
  - [x] 9.2 Configure CORS in app/main.py
    - Import CORS from flask_cors
    - Configure CORS with origins ["http://localhost:5173", "http://localhost:8080"]
    - Allow methods ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
    - Allow headers ["Content-Type", "Authorization"]
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_
  
  - [ ]* 9.3 Write property test for CORS headers
    - **Property 23: CORS Headers Present**
    - **Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5**
  
  - [ ]* 9.4 Write unit tests for CORS configuration
    - Test OPTIONS preflight requests return correct headers
    - Test Access-Control-Allow-Origin header is present
    - Test allowed methods are correct
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

- [x] 10. Checkpoint - Ensure all backend tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Set up Vue.js 3 frontend project
  - [x] 11.1 Create Vue.js 3 project with Vite
    - Run `npm create vite@latest frontend -- --template vue`
    - Navigate to frontend directory
    - Install dependencies with `npm install`
    - _Requirements: 12.1_
  
  - [x] 11.2 Install Bootstrap 5 and dependencies
    - Install bootstrap with `npm install bootstrap@5`
    - Import Bootstrap CSS in main.js
    - _Requirements: 12.3, 13.1_
  
  - [x] 11.3 Configure API base URL
    - Create config.js with API_BASE_URL constant
    - Set to "http://localhost:5000" for development
    - _Requirements: 12.1_

- [x] 12. Create API service layer
  - [x] 12.1 Implement WorkshopService API client
    - Create api/workshopService.js
    - Implement getWorkshops() method (GET /workshops)
    - Implement getWorkshop(id) method (GET /workshops/{id})
    - Implement registerForWorkshop(id, data) method (POST /workshops/{id}/registrations)
    - Implement getChallenges(id, role, email) method (GET /workshops/{id}/challenges)
    - Implement _handleResponse() for JSON parsing
    - Implement _handleError() for error formatting
    - _Requirements: 12.1, 18.1_
  
  - [ ]* 12.2 Write unit tests for API service
    - Mock fetch API
    - Test successful responses are parsed correctly
    - Test error responses are formatted correctly
    - Test network errors are handled
    - _Requirements: 12.1, 19.1, 19.2_

- [x] 13. Implement WorkshopList component
  - [x] 13.1 Create WorkshopList.vue component
    - Set up component with Composition API
    - Create reactive state for workshops, loading, error, statusFilter, searchQuery
    - Implement fetchWorkshops() method to call API
    - Implement computed filteredWorkshops property
    - Implement handleStatusFilterChange() method
    - Implement handleSearchChange() method
    - Display loading indicator while fetching
    - Display error message on failure
    - Render FilterBar, SearchBox, and WorkshopCard components
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 14.1, 14.2, 14.3, 14.4, 15.1, 15.2, 15.3, 15.4, 15.5_
  
  - [ ]* 13.2 Write unit tests for WorkshopList component
    - Test component fetches workshops on mount
    - Test loading indicator is displayed
    - Test error message is displayed on failure
    - Test workshops are rendered
    - _Requirements: 12.1, 12.4, 12.5_
  
  - [ ]* 13.3 Write property test for status filter correctness
    - **Property 17: Status Filter Correctness**
    - **Validates: Requirements 14.2, 14.3**
  
  - [ ]* 13.4 Write property test for search filter correctness
    - **Property 18: Search Filter Correctness**
    - **Validates: Requirements 15.2, 15.3**
  
  - [ ]* 13.5 Write property test for combined filter correctness
    - **Property 19: Combined Filter Correctness**
    - **Validates: Requirements 15.5**

- [x] 14. Implement FilterBar component
  - [x] 14.1 Create FilterBar.vue component
    - Accept currentFilter prop
    - Accept onFilterChange callback prop
    - Render button group with "All", "Pending", "Ongoing", "Completed" buttons
    - Apply btn-primary class to active filter button
    - Emit filter change events
    - _Requirements: 14.1, 14.2, 14.3, 14.4_
  
  - [ ]* 14.2 Write unit tests for FilterBar component
    - Test all filter buttons are rendered
    - Test active filter has correct class
    - Test clicking button emits filter change event
    - _Requirements: 14.1, 14.2, 14.3, 14.4_

- [x] 15. Implement SearchBox component
  - [x] 15.1 Create SearchBox.vue component
    - Accept modelValue prop
    - Accept onUpdate callback prop
    - Create local state for input value
    - Implement debounced input handler (300ms delay)
    - Emit update events after debounce
    - _Requirements: 15.1, 15.2, 15.3, 15.4_
  
  - [ ]* 15.2 Write unit tests for SearchBox component
    - Test input value is bound correctly
    - Test debouncing delays emit
    - Test update event is emitted after debounce
    - _Requirements: 15.1, 15.4_

- [x] 16. Implement WorkshopCard component
  - [x] 16.1 Create WorkshopCard.vue component
    - Accept workshop prop
    - Display title, description, date, time, location, capacity
    - Implement computed availableSpots property (capacity - registration count)
    - Implement computed statusBadgeClass property
    - Display status badge with correct color (pending=blue, ongoing=green, completed=gray)
    - Implement computed showRegisterButton property
    - Display "Full" when availableSpots is 0
    - Display registration button based on status and signups_enabled
    - Disable registration button when full
    - Emit viewDetails event on click
    - Emit register event on button click
    - _Requirements: 12.2, 13.1, 13.2, 13.3, 16.1, 16.2, 16.3, 17.1, 17.2, 17.3, 17.4_
  
  - [ ]* 16.2 Write unit tests for WorkshopCard component
    - Test workshop data is displayed correctly
    - Test status badge has correct color
    - Test available spots calculation
    - Test "Full" is displayed when capacity reached
    - Test registration button visibility rules
    - Test registration button is disabled when full
    - _Requirements: 12.2, 13.1, 13.2, 13.3, 16.1, 16.2, 16.3, 17.1, 17.2, 17.3, 17.4_
  
  - [ ]* 16.3 Write property test for available spots calculation
    - **Property 20: Available Spots Calculation**
    - **Validates: Requirements 16.1, 16.2**
  
  - [ ]* 16.4 Write property test for registration button visibility
    - **Property 21: Registration Button Visibility**
    - **Validates: Requirements 17.1, 17.3, 17.4**
  
  - [ ]* 16.5 Write property test for registration button disabled when full
    - **Property 22: Registration Button Disabled When Full**
    - **Validates: Requirements 17.2**

- [x] 17. Implement WorkshopDetails component
  - [x] 17.1 Create WorkshopDetails.vue component
    - Accept workshopId prop
    - Create reactive state for workshop, loading, error, registrationForm, submitting, registrationError, registrationSuccess
    - Implement fetchWorkshopDetails() method
    - Display all workshop fields
    - Display registration form with name and email inputs
    - Implement handleRegisterSubmit() method
    - Display registration button based on eligibility rules
    - Display success message after successful registration
    - Display error message on registration failure
    - Implement handleBackToList() method
    - _Requirements: 18.1, 18.2, 18.3, 18.4, 19.1, 19.2, 19.3, 19.4, 19.5_
  
  - [ ]* 17.2 Write unit tests for WorkshopDetails component
    - Test component fetches workshop details on mount
    - Test all workshop fields are displayed
    - Test registration form is displayed when eligible
    - Test registration form submission
    - Test success message is displayed after registration
    - Test error message is displayed on failure
    - Test back to list navigation
    - _Requirements: 18.1, 18.2, 18.3, 18.4, 19.1, 19.2, 19.3, 19.4, 19.5_

- [x] 18. Implement error handling and loading states
  - [x] 18.1 Add error alert component to WorkshopList
    - Display Bootstrap alert with error message
    - Add dismiss button
    - Add retry button
    - _Requirements: 12.5, 19.1, 19.2, 19.3, 19.4, 19.5_
  
  - [x] 18.2 Add loading spinner to WorkshopList
    - Display Bootstrap spinner while loading
    - Center spinner in viewport
    - _Requirements: 12.4_
  
  - [x] 18.3 Add error handling to WorkshopDetails
    - Display error alerts for fetch failures
    - Display error alerts for registration failures
    - Provide retry functionality
    - _Requirements: 19.1, 19.2, 19.3, 19.4, 19.5_

- [x] 19. Wire frontend components together
  - [x] 19.1 Create main App.vue component
    - Set up routing between WorkshopList and WorkshopDetails
    - Handle navigation state
    - Apply Bootstrap container layout
    - _Requirements: 12.3, 18.3_
  
  - [x] 19.2 Update main.js entry point
    - Import and mount App component
    - Import Bootstrap CSS
    - _Requirements: 12.3_
  
  - [ ]* 19.3 Write integration tests for frontend flow
    - Test navigation from list to details
    - Test navigation from details back to list
    - Test filtering and searching in list view
    - Test registration flow from details view
    - _Requirements: 12.1, 14.4, 15.4, 18.1, 18.2, 18.3, 18.4_

- [x] 20. Checkpoint - Ensure all frontend tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 21. End-to-end integration testing
  - [ ]* 21.1 Write E2E test for status management flow
    - Start backend server
    - Create workshop with default status
    - Update status to ongoing
    - Verify status change persists
    - Update status to completed
    - Verify status change persists
    - _Requirements: 1.1, 1.2, 1.4, 2.1, 2.2, 2.3_
  
  - [ ]* 21.2 Write E2E test for signup control flow
    - Create workshop with signups enabled
    - Disable signups
    - Attempt registration and verify rejection
    - Enable signups
    - Attempt registration and verify success
    - _Requirements: 3.1, 3.2, 3.3, 4.1, 4.2, 4.3, 5.4_
  
  - [ ]* 21.3 Write E2E test for challenge access flow
    - Create workshop with pending status
    - Create challenges
    - Verify organizer can access challenges
    - Verify participant cannot access challenges
    - Update status to ongoing
    - Register participant
    - Verify registered participant can access challenges
    - Verify unregistered participant cannot access challenges
    - Update status to completed
    - Verify participant cannot access challenges
    - Verify organizer can still access challenges
    - _Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 9.1, 9.2_
  
  - [ ]* 21.4 Write E2E test for frontend-backend integration
    - Start both backend and frontend servers
    - Open frontend in browser
    - Verify workshops are displayed
    - Filter by status and verify results
    - Search by text and verify results
    - Click workshop to view details
    - Register for workshop
    - Verify registration success
    - Verify available spots decrease
    - _Requirements: 11.1, 12.1, 12.2, 14.2, 14.3, 15.2, 15.3, 16.1, 16.2, 17.1, 18.1, 18.2_

- [x] 22. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples, edge cases, and UI interactions
- Backend uses Python with Flask and hypothesis for property-based testing
- Frontend uses Vue.js 3 with Composition API and fast-check for property-based testing
- CORS configuration enables frontend-backend communication during development
- All new fields have default values for backward compatibility
- Registration eligibility depends on both status and signups_enabled
- Challenge visibility is controlled by workshop status and user role
