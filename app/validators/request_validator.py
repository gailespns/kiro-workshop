"""
Workshop Management Backend - RequestValidator

This module provides the RequestValidator class for validating incoming API request data.
It implements fail-fast validation with detailed error messages.
"""

import re
from datetime import datetime
from typing import Tuple


class RequestValidator:
    """
    Validates incoming API request data for workshops, challenges, and registrations.
    
    Returns validation results as (is_valid: bool, error_messages: list[str]) tuples.
    """
    
    # Valid delivery modes for workshops
    VALID_DELIVERY_MODES = {"online", "face-to-face", "hybrid"}
    
    # Valid workshop statuses
    VALID_STATUSES = {"pending", "ongoing", "completed"}
    
    # Field length constraints
    TITLE_MIN_LENGTH = 1
    TITLE_MAX_LENGTH = 200
    DESCRIPTION_MAX_LENGTH = 2000
    LOCATION_MAX_LENGTH = 500
    INSTRUCTOR_MAX_LENGTH = 200
    
    def validate_workshop(self, data: dict) -> Tuple[bool, list[str]]:
        """
        Validates workshop data.
        
        Checks:
        - Required fields: title, date, time, capacity, delivery_mode
        - Title length (1-200 characters)
        - Description length (max 2000 characters)
        - Duration is positive integer
        - Location length (max 500 characters)
        - Instructor length (max 200 characters)
        - Capacity is positive integer
        - Delivery_mode is one of: online, face-to-face, hybrid
        - Date format is ISO 8601 (YYYY-MM-DD)
        
        Args:
            data: Workshop data dictionary
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        # Check required fields
        required_fields = ["title", "date", "time", "capacity", "delivery_mode"]
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append(f"Missing required field: {field}")
        
        # If required fields are missing, return early
        if errors:
            return (False, errors)
        
        # Validate title length
        title = data.get("title", "")
        if len(title) < self.TITLE_MIN_LENGTH:
            errors.append(f"Title must be at least {self.TITLE_MIN_LENGTH} character")
        elif len(title) > self.TITLE_MAX_LENGTH:
            errors.append(f"Title must not exceed {self.TITLE_MAX_LENGTH} characters")
        
        # Validate description length (optional field)
        if "description" in data and data["description"] is not None:
            description = data["description"]
            if len(description) > self.DESCRIPTION_MAX_LENGTH:
                errors.append(f"Description must not exceed {self.DESCRIPTION_MAX_LENGTH} characters")
        
        # Validate duration (optional field, but must be positive if provided)
        if "duration" in data and data["duration"] is not None:
            duration = data["duration"]
            if not isinstance(duration, int) or duration <= 0:
                errors.append("Duration must be a positive integer")
        
        # Validate location length (optional field)
        if "location" in data and data["location"] is not None:
            location = data["location"]
            if len(location) > self.LOCATION_MAX_LENGTH:
                errors.append(f"Location must not exceed {self.LOCATION_MAX_LENGTH} characters")
        
        # Validate instructor length (optional field)
        if "instructor" in data and data["instructor"] is not None:
            instructor = data["instructor"]
            if len(instructor) > self.INSTRUCTOR_MAX_LENGTH:
                errors.append(f"Instructor must not exceed {self.INSTRUCTOR_MAX_LENGTH} characters")
        
        # Validate capacity is positive integer
        capacity = data.get("capacity")
        if not isinstance(capacity, int) or capacity <= 0:
            errors.append("Capacity must be a positive integer")
        
        # Validate delivery_mode
        delivery_mode = data.get("delivery_mode", "")
        if delivery_mode not in self.VALID_DELIVERY_MODES:
            errors.append(f"Invalid delivery_mode: must be one of {', '.join(sorted(self.VALID_DELIVERY_MODES))}")
        
        # Validate date format
        date_str = data.get("date", "")
        if not self.validate_date_format(date_str):
            errors.append("Invalid date format: must be ISO 8601 format (YYYY-MM-DD)")
        
        return (len(errors) == 0, errors)
    
    def validate_challenge(self, data: dict, is_participant: bool = False) -> Tuple[bool, list[str]]:
        """
        Validates challenge data.
        
        Checks:
        - Required fields: title, description
        - Title is non-empty
        - Description is non-empty
        - html_content can be empty string
        - For participant challenges: participant_id is required
        
        Args:
            data: Challenge data dictionary
            is_participant: True if this is a participant challenge, False for organizer
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        # Check required fields
        required_fields = ["title", "description"]
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append(f"Missing required field: {field}")
        
        # Validate title is non-empty (additional check beyond required field check)
        if "title" in data and data["title"] is not None:
            title = data["title"]
            if isinstance(title, str) and len(title.strip()) == 0:
                errors.append("Title must be non-empty")
        
        # Validate description is non-empty (additional check beyond required field check)
        if "description" in data and data["description"] is not None:
            description = data["description"]
            if isinstance(description, str) and len(description.strip()) == 0:
                errors.append("Description must be non-empty")
        
        # For participant challenges, participant_id is required
        if is_participant:
            if "participant_id" not in data or data["participant_id"] is None or data["participant_id"] == "":
                errors.append("Missing required field: participant_id")
        
        return (len(errors) == 0, errors)
    
    def validate_registration(self, data: dict) -> Tuple[bool, list[str]]:
        """
        Validates registration data.
        
        Checks:
        - Required fields: participant_name, participant_email
        - Email format is valid
        
        Args:
            data: Registration data dictionary
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        # Check required fields
        required_fields = ["participant_name", "participant_email"]
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append(f"Missing required field: {field}")
        
        # If required fields are missing, return early
        if errors:
            return (False, errors)
        
        # Validate email format
        email = data.get("participant_email", "")
        if not self.validate_email_format(email):
            errors.append("Invalid email format")
        
        return (len(errors) == 0, errors)
    
    def validate_status(self, status: str) -> Tuple[bool, list[str]]:
        """
        Validates workshop status value.
        
        Checks:
        - Status is one of: pending, ongoing, completed
        
        Args:
            status: Status string to validate
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        if not status or not isinstance(status, str):
            errors.append("Status is required")
        elif status not in self.VALID_STATUSES:
            errors.append(f"Invalid status: must be one of {', '.join(sorted(self.VALID_STATUSES))}")
        
        return (len(errors) == 0, errors)
    
    def validate_signups_enabled(self, signups_enabled: any) -> Tuple[bool, list[str]]:
        """
        Validates signups_enabled value is boolean.
        
        Checks:
        - Value is boolean type
        
        Args:
            signups_enabled: Value to validate
        
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        if not isinstance(signups_enabled, bool):
            errors.append("signups_enabled must be a boolean")
        
        return (len(errors) == 0, errors)
    
    def validate_date_format(self, date_str: str) -> bool:
        """
        Validates ISO 8601 date format (YYYY-MM-DD).
        
        Args:
            date_str: Date string to validate
        
        Returns:
            True if valid, False otherwise
        """
        if not date_str or not isinstance(date_str, str):
            return False
        
        try:
            # Try to parse the date using ISO 8601 format
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_email_format(self, email: str) -> bool:
        """
        Validates email format using a simple regex pattern.
        
        Args:
            email: Email string to validate
        
        Returns:
            True if valid, False otherwise
        """
        if not email or not isinstance(email, str):
            return False
        
        # Simple email regex pattern
        # Matches: local-part@domain
        # Local part: alphanumeric, dots, hyphens, underscores
        # Domain: alphanumeric, dots, hyphens with at least one dot
        email_pattern = r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        return re.match(email_pattern, email) is not None
