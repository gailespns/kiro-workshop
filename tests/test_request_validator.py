"""
Unit tests for RequestValidator class.

Tests validation logic for workshops, challenges, and registrations.
"""

import pytest
from app.validators.request_validator import RequestValidator


class TestWorkshopValidation:
    """Tests for workshop validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_workshop_data(self):
        """Test validation passes for valid workshop data."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_workshop_with_optional_fields(self):
        """Test validation passes with all optional fields."""
        data = {
            "title": "Python Workshop",
            "description": "Learn Python basics",
            "date": "2024-03-15",
            "time": "14:00",
            "duration": 120,
            "location": "Room 101",
            "capacity": 30,
            "instructor": "Jane Doe",
            "delivery_mode": "online"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_missing_required_field_title(self):
        """Test validation fails when title is missing."""
        data = {
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: title" in errors
    
    def test_missing_required_field_date(self):
        """Test validation fails when date is missing."""
        data = {
            "title": "Python Workshop",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: date" in errors
    
    def test_missing_required_field_time(self):
        """Test validation fails when time is missing."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: time" in errors
    
    def test_missing_required_field_capacity(self):
        """Test validation fails when capacity is missing."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: capacity" in errors
    
    def test_missing_required_field_delivery_mode(self):
        """Test validation fails when delivery_mode is missing."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: delivery_mode" in errors
    
    def test_empty_title(self):
        """Test validation fails when title is empty."""
        data = {
            "title": "",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Missing required field: title" in errors
    
    def test_title_too_long(self):
        """Test validation fails when title exceeds 200 characters."""
        data = {
            "title": "A" * 201,
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Title must not exceed 200 characters" in errors
    
    def test_title_at_max_length(self):
        """Test validation passes when title is exactly 200 characters."""
        data = {
            "title": "A" * 200,
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_description_too_long(self):
        """Test validation fails when description exceeds 2000 characters."""
        data = {
            "title": "Python Workshop",
            "description": "A" * 2001,
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Description must not exceed 2000 characters" in errors
    
    def test_description_at_max_length(self):
        """Test validation passes when description is exactly 2000 characters."""
        data = {
            "title": "Python Workshop",
            "description": "A" * 2000,
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_duration_negative(self):
        """Test validation fails when duration is negative."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "duration": -10,
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Duration must be a positive integer" in errors
    
    def test_duration_zero(self):
        """Test validation fails when duration is zero."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "duration": 0,
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Duration must be a positive integer" in errors
    
    def test_duration_not_integer(self):
        """Test validation fails when duration is not an integer."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "duration": "120",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Duration must be a positive integer" in errors
    
    def test_location_too_long(self):
        """Test validation fails when location exceeds 500 characters."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "location": "A" * 501,
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Location must not exceed 500 characters" in errors
    
    def test_instructor_too_long(self):
        """Test validation fails when instructor exceeds 200 characters."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "instructor": "A" * 201,
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Instructor must not exceed 200 characters" in errors
    
    def test_capacity_negative(self):
        """Test validation fails when capacity is negative."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": -10,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Capacity must be a positive integer" in errors
    
    def test_capacity_zero(self):
        """Test validation fails when capacity is zero."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 0,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Capacity must be a positive integer" in errors
    
    def test_capacity_not_integer(self):
        """Test validation fails when capacity is not an integer."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": "30",
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert "Capacity must be a positive integer" in errors
    
    def test_invalid_delivery_mode(self):
        """Test validation fails with invalid delivery_mode."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "invalid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert any("Invalid delivery_mode" in error for error in errors)
    
    def test_valid_delivery_mode_online(self):
        """Test validation passes with delivery_mode 'online'."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "online"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
    
    def test_valid_delivery_mode_face_to_face(self):
        """Test validation passes with delivery_mode 'face-to-face'."""
        data = {
            "title": "Python Workshop",
            "date": "2024-03-15",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "face-to-face"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is True
    
    def test_invalid_date_format(self):
        """Test validation fails with invalid date format."""
        data = {
            "title": "Python Workshop",
            "date": "15-03-2024",
            "time": "14:00",
            "capacity": 30,
            "delivery_mode": "hybrid"
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert any("Invalid date format" in error for error in errors)
    
    def test_multiple_validation_errors(self):
        """Test validation returns multiple errors."""
        data = {
            "title": "A" * 201,  # Too long
            "date": "invalid-date",  # Invalid format
            "time": "14:00",
            "capacity": -10,  # Negative
            "delivery_mode": "invalid"  # Invalid value
        }
        
        is_valid, errors = self.validator.validate_workshop(data)
        
        assert is_valid is False
        assert len(errors) >= 4  # Should have at least 4 errors


class TestDateFormatValidation:
    """Tests for date format validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_date_format(self):
        """Test valid ISO 8601 date format."""
        assert self.validator.validate_date_format("2024-03-15") is True
    
    def test_invalid_date_format_dmy(self):
        """Test invalid date format (DD-MM-YYYY)."""
        assert self.validator.validate_date_format("15-03-2024") is False
    
    def test_invalid_date_format_mdy(self):
        """Test invalid date format (MM/DD/YYYY)."""
        assert self.validator.validate_date_format("03/15/2024") is False
    
    def test_invalid_date_format_no_separators(self):
        """Test invalid date format (YYYYMMDD)."""
        assert self.validator.validate_date_format("20240315") is False
    
    def test_invalid_date_value(self):
        """Test invalid date value (e.g., month 13)."""
        assert self.validator.validate_date_format("2024-13-01") is False
    
    def test_invalid_date_value_day(self):
        """Test invalid date value (e.g., day 32)."""
        assert self.validator.validate_date_format("2024-03-32") is False
    
    def test_empty_date_string(self):
        """Test empty date string."""
        assert self.validator.validate_date_format("") is False
    
    def test_none_date(self):
        """Test None date value."""
        assert self.validator.validate_date_format(None) is False


class TestChallengeValidation:
    """Tests for challenge validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_organizer_challenge(self):
        """Test validation passes for valid organizer challenge."""
        data = {
            "title": "Build a Calculator",
            "description": "Create a simple calculator app"
        }
        
        is_valid, errors = self.validator.validate_challenge(data, is_participant=False)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_participant_challenge(self):
        """Test validation passes for valid participant challenge."""
        data = {
            "title": "My Challenge",
            "description": "Custom challenge description",
            "participant_id": "participant@example.com"
        }
        
        is_valid, errors = self.validator.validate_challenge(data, is_participant=True)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_missing_title(self):
        """Test validation fails when title is missing."""
        data = {
            "description": "Challenge description"
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Missing required field: title" in errors
    
    def test_missing_description(self):
        """Test validation fails when description is missing."""
        data = {
            "title": "Challenge Title"
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Missing required field: description" in errors
    
    def test_empty_title(self):
        """Test validation fails when title is empty."""
        data = {
            "title": "",
            "description": "Challenge description"
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Missing required field: title" in errors
    
    def test_participant_challenge_missing_participant_id(self):
        """Test validation fails when participant_id is missing for participant challenge."""
        data = {
            "title": "My Challenge",
            "description": "Custom challenge description"
        }
        
        is_valid, errors = self.validator.validate_challenge(data, is_participant=True)
        
        assert is_valid is False
        assert "Missing required field: participant_id" in errors


class TestRegistrationValidation:
    """Tests for registration validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_registration(self):
        """Test validation passes for valid registration."""
        data = {
            "participant_name": "John Smith",
            "participant_email": "john@example.com"
        }
        
        is_valid, errors = self.validator.validate_registration(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_missing_participant_name(self):
        """Test validation fails when participant_name is missing."""
        data = {
            "participant_email": "john@example.com"
        }
        
        is_valid, errors = self.validator.validate_registration(data)
        
        assert is_valid is False
        assert "Missing required field: participant_name" in errors
    
    def test_missing_participant_email(self):
        """Test validation fails when participant_email is missing."""
        data = {
            "participant_name": "John Smith"
        }
        
        is_valid, errors = self.validator.validate_registration(data)
        
        assert is_valid is False
        assert "Missing required field: participant_email" in errors
    
    def test_empty_participant_name(self):
        """Test validation fails when participant_name is empty."""
        data = {
            "participant_name": "",
            "participant_email": "john@example.com"
        }
        
        is_valid, errors = self.validator.validate_registration(data)
        
        assert is_valid is False
        assert "Missing required field: participant_name" in errors
    
    def test_invalid_email_format(self):
        """Test validation fails with invalid email format."""
        data = {
            "participant_name": "John Smith",
            "participant_email": "invalid-email"
        }
        
        is_valid, errors = self.validator.validate_registration(data)
        
        assert is_valid is False
        assert "Invalid email format" in errors


class TestEmailFormatValidation:
    """Tests for email format validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_email(self):
        """Test valid email format."""
        assert self.validator.validate_email_format("user@example.com") is True
    
    def test_valid_email_with_subdomain(self):
        """Test valid email with subdomain."""
        assert self.validator.validate_email_format("user@mail.example.com") is True
    
    def test_valid_email_with_dots(self):
        """Test valid email with dots in local part."""
        assert self.validator.validate_email_format("first.last@example.com") is True
    
    def test_valid_email_with_hyphens(self):
        """Test valid email with hyphens."""
        assert self.validator.validate_email_format("user-name@example.com") is True
    
    def test_valid_email_with_underscores(self):
        """Test valid email with underscores."""
        assert self.validator.validate_email_format("user_name@example.com") is True
    
    def test_invalid_email_no_at(self):
        """Test invalid email without @ symbol."""
        assert self.validator.validate_email_format("userexample.com") is False
    
    def test_invalid_email_no_domain(self):
        """Test invalid email without domain."""
        assert self.validator.validate_email_format("user@") is False
    
    def test_invalid_email_no_local_part(self):
        """Test invalid email without local part."""
        assert self.validator.validate_email_format("@example.com") is False
    
    def test_invalid_email_no_tld(self):
        """Test invalid email without top-level domain."""
        assert self.validator.validate_email_format("user@example") is False
    
    def test_invalid_email_spaces(self):
        """Test invalid email with spaces."""
        assert self.validator.validate_email_format("user name@example.com") is False
    
    def test_empty_email(self):
        """Test empty email string."""
        assert self.validator.validate_email_format("") is False
    
    def test_none_email(self):
        """Test None email value."""
        assert self.validator.validate_email_format(None) is False



class TestStatusValidation:
    """Tests for status validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_status_pending(self):
        """Test validation passes for 'pending' status."""
        is_valid, errors = self.validator.validate_status("pending")
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_status_ongoing(self):
        """Test validation passes for 'ongoing' status."""
        is_valid, errors = self.validator.validate_status("ongoing")
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_status_completed(self):
        """Test validation passes for 'completed' status."""
        is_valid, errors = self.validator.validate_status("completed")
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_invalid_status(self):
        """Test validation fails for invalid status."""
        is_valid, errors = self.validator.validate_status("invalid")
        
        assert is_valid is False
        assert any("Invalid status" in error for error in errors)
    
    def test_empty_status(self):
        """Test validation fails for empty status."""
        is_valid, errors = self.validator.validate_status("")
        
        assert is_valid is False
        assert "Status is required" in errors
    
    def test_none_status(self):
        """Test validation fails for None status."""
        is_valid, errors = self.validator.validate_status(None)
        
        assert is_valid is False
        assert "Status is required" in errors
    
    def test_non_string_status(self):
        """Test validation fails for non-string status."""
        is_valid, errors = self.validator.validate_status(123)
        
        assert is_valid is False
        assert "Status is required" in errors


class TestSignupsEnabledValidation:
    """Tests for signups_enabled validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_signups_enabled_true(self):
        """Test validation passes for True value."""
        is_valid, errors = self.validator.validate_signups_enabled(True)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_signups_enabled_false(self):
        """Test validation passes for False value."""
        is_valid, errors = self.validator.validate_signups_enabled(False)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_invalid_signups_enabled_string(self):
        """Test validation fails for string value."""
        is_valid, errors = self.validator.validate_signups_enabled("true")
        
        assert is_valid is False
        assert "signups_enabled must be a boolean" in errors
    
    def test_invalid_signups_enabled_integer(self):
        """Test validation fails for integer value."""
        is_valid, errors = self.validator.validate_signups_enabled(1)
        
        assert is_valid is False
        assert "signups_enabled must be a boolean" in errors
    
    def test_invalid_signups_enabled_none(self):
        """Test validation fails for None value."""
        is_valid, errors = self.validator.validate_signups_enabled(None)
        
        assert is_valid is False
        assert "signups_enabled must be a boolean" in errors


class TestChallengeFieldValidation:
    """Tests for extended challenge field validation."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = RequestValidator()
    
    def test_valid_challenge_with_all_fields(self):
        """Test validation passes with all fields including html_content."""
        data = {
            "title": "Build a Calculator",
            "description": "Create a simple calculator app",
            "html_content": "<h2>Challenge Details</h2><p>Build a calculator...</p>"
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_valid_challenge_with_empty_html_content(self):
        """Test validation passes with empty html_content."""
        data = {
            "title": "Build a Calculator",
            "description": "Create a simple calculator app",
            "html_content": ""
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_invalid_challenge_whitespace_only_title(self):
        """Test validation fails when title is whitespace only."""
        data = {
            "title": "   ",
            "description": "Create a simple calculator app"
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Title must be non-empty" in errors
    
    def test_invalid_challenge_whitespace_only_description(self):
        """Test validation fails when description is whitespace only."""
        data = {
            "title": "Build a Calculator",
            "description": "   "
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Description must be non-empty" in errors
    
    def test_invalid_challenge_both_whitespace(self):
        """Test validation fails when both title and description are whitespace."""
        data = {
            "title": "   ",
            "description": "   "
        }
        
        is_valid, errors = self.validator.validate_challenge(data)
        
        assert is_valid is False
        assert "Title must be non-empty" in errors
        assert "Description must be non-empty" in errors
