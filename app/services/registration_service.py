"""
Workshop Management Backend - RegistrationService

This module provides the RegistrationService class for implementing business logic
related to registration management operations.
"""

from typing import Tuple


class RegistrationService:
    """
    Implements business logic for registration management.
    
    Coordinates validation and persistence operations, enforces capacity limits
    and duplicate prevention, and returns standardized responses.
    """
    
    def __init__(self, registration_store, workshop_store, validator):
        """
        Initialize the RegistrationService with dependencies.
        
        Args:
            registration_store: RegistrationStore instance for data persistence
            workshop_store: WorkshopStore instance for workshop validation
            validator: RequestValidator instance for data validation
        """
        self.registration_store = registration_store
        self.workshop_store = workshop_store
        self.validator = validator
    
    def _check_registration_eligibility(self, workshop: dict) -> Tuple[bool, str]:
        """
        Checks if registration is allowed based on status and signup settings.
        
        Args:
            workshop: Workshop dictionary with status and signups_enabled
        
        Returns:
            (is_eligible: bool, error_message: str)
        """
        # Check if signups are enabled
        signups_enabled = workshop.get("signups_enabled", True)
        if not signups_enabled:
            return False, "Signups are currently disabled"
        
        # Check if workshop status is pending
        status = workshop.get("status", "pending")
        if status != "pending":
            return False, "Workshop is not accepting registrations"
        
        return True, ""
    
    def create_registration(self, workshop_id: str, data: dict) -> Tuple[dict, int]:
        """
        Registers a participant for a workshop.
        
        Validates that the workshop exists, validates registration data,
        checks for duplicate registrations, enforces capacity limits,
        and persists the registration.
        
        Args:
            workshop_id: The unique identifier of the workshop
            data: Registration data dictionary
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        # Validate workshop exists
        try:
            workshop = self.workshop_store.get_by_id(workshop_id)
            
            if workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to validate workshop",
                "data": {}
            }, 500
        
        # Check registration eligibility
        is_eligible, error_message = self._check_registration_eligibility(workshop)
        if not is_eligible:
            return {
                "success": False,
                "error": error_message,
                "data": {}
            }, 403
        
        # Validate registration data
        is_valid, errors = self.validator.validate_registration(data)
        
        if not is_valid:
            return {
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }, 400
        
        # Check for duplicate registration
        try:
            participant_email = data.get("participant_email")
            existing_registration = self.registration_store.get_by_email_and_workshop(
                participant_email, workshop_id
            )
            
            if existing_registration is not None:
                return {
                    "success": False,
                    "error": "Participant is already registered for this workshop",
                    "data": {}
                }, 409
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to check existing registrations",
                "data": {}
            }, 500
        
        # Check workshop capacity
        try:
            existing_registrations = self.registration_store.get_by_workshop(workshop_id)
            workshop_capacity = workshop.get("capacity", 0)
            
            if len(existing_registrations) >= workshop_capacity:
                return {
                    "success": False,
                    "error": "Workshop is at full capacity",
                    "data": {}
                }, 409
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to check workshop capacity",
                "data": {}
            }, 500
        
        # Create registration
        try:
            registration_data = {
                **data,
                "workshop_id": workshop_id
            }
            registration = self.registration_store.create(registration_data)
            
            return {
                "success": True,
                "data": registration
            }, 201
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to create registration",
                "data": {}
            }, 500
    def _check_registration_eligibility(self, workshop: dict) -> Tuple[bool, str]:
        """
        Checks if registration is allowed based on status and signup settings.

        Args:
            workshop: Workshop dictionary with status and signups_enabled

        Returns:
            (is_eligible: bool, error_message: str)
        """
        # Check if signups are enabled
        signups_enabled = workshop.get("signups_enabled", True)
        if not signups_enabled:
            return False, "Signups are currently disabled"

        # Check if workshop status is pending
        status = workshop.get("status", "pending")
        if status != "pending":
            return False, "Workshop is not accepting registrations"

        return True, ""

    
    def list_registrations(self) -> Tuple[dict, int]:
        """
        Lists all registrations.
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": [...]} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            registrations = self.registration_store.get_all()
            
            return {
                "success": True,
                "data": registrations
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to list registrations",
                "data": {}
            }, 500
