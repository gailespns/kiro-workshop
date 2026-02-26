"""
Workshop Management Backend - ChallengeService

This module provides the ChallengeService class for implementing business logic
related to challenge management operations.
"""

from typing import Tuple


class ChallengeService:
    """
    Implements business logic for challenge management.
    
    Coordinates validation and persistence operations for both organizer
    and participant challenges, and returns standardized responses.
    """
    
    def __init__(self, challenge_store, workshop_store, validator, registration_store=None):
        """
        Initialize the ChallengeService with dependencies.
        
        Args:
            challenge_store: ChallengeStore instance for data persistence
            workshop_store: WorkshopStore instance for workshop validation
            validator: RequestValidator instance for data validation
            registration_store: RegistrationStore instance for checking registration status (optional)
        """
        self.challenge_store = challenge_store
        self.workshop_store = workshop_store
        self.validator = validator
        self.registration_store = registration_store
    
    def create_organizer_challenge(self, workshop_id: str, data: dict) -> Tuple[dict, int]:
        """
        Creates a challenge for a workshop (organizer).
        
        Validates that the workshop exists, validates challenge data,
        and persists the challenge with workshop association.
        
        Args:
            workshop_id: The unique identifier of the workshop
            data: Challenge data dictionary
        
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
        
        # Validate challenge data
        is_valid, errors = self.validator.validate_challenge(data, is_participant=False)
        
        if not is_valid:
            return {
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }, 400
        
        # Create challenge with workshop association
        try:
            challenge_data = {
                **data,
                "workshop_id": workshop_id,
                "created_by": "organizer"
            }
            challenge = self.challenge_store.create(challenge_data)
            
            return {
                "success": True,
                "data": challenge
            }, 201
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to create challenge",
                "data": {}
            }, 500
    
    def create_participant_challenge(self, data: dict) -> Tuple[dict, int]:
        """
        Creates a challenge by a participant (limited to one).
        
        Validates challenge data, checks if participant already created a challenge,
        and persists the challenge if allowed.
        
        Args:
            data: Challenge data dictionary including participant_id
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        # Validate challenge data (participant mode)
        is_valid, errors = self.validator.validate_challenge(data, is_participant=True)
        
        if not is_valid:
            return {
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }, 400
        
        # Check if participant already created a challenge
        try:
            participant_id = data.get("participant_id")
            existing_challenges = self.challenge_store.get_by_participant(participant_id)
            
            if len(existing_challenges) > 0:
                return {
                    "success": False,
                    "error": "Participant has already created a challenge",
                    "data": {}
                }, 403
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to check existing challenges",
                "data": {}
            }, 500
        
        # Create participant challenge
        try:
            challenge_data = {
                **data,
                "created_by": "participant"
            }
            challenge = self.challenge_store.create(challenge_data)
            
            return {
                "success": True,
                "data": challenge
            }, 201
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to create challenge",
                "data": {}
            }, 500

    
    def list_challenges(self, workshop_id: str, user_role: str = "participant",
                       participant_email: str = None) -> Tuple[dict, int]:
        """
        Lists challenges for a workshop with access control.
        
        Args:
            workshop_id: Workshop identifier
            user_role: "organizer" or "participant"
            participant_email: Email for registration verification
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": [...]} or 
                           {"success": False, "error": "...", "data": {}}
        """
        # Retrieve workshop by ID
        try:
            workshop = self.workshop_store.get_by_id(workshop_id)
            
            # Return 404 if workshop not found
            if workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to retrieve workshop",
                "data": {}
            }, 500
        
        # Call _check_challenge_access() to verify access
        has_access, error_message = self._check_challenge_access(
            workshop, user_role, participant_email
        )
        
        # Return 403 with error message if access denied
        if not has_access:
            return {
                "success": False,
                "error": error_message,
                "data": {}
            }, 403
        
        # Retrieve and return challenges for workshop
        try:
            challenges = self.challenge_store.get_by_workshop(workshop_id)
            
            return {
                "success": True,
                "data": challenges
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to retrieve challenges",
                "data": {}
            }, 500
    
    def _check_challenge_access(self, workshop: dict, user_role: str,
                               participant_email: str) -> Tuple[bool, str]:
        """
        Checks if user has access to challenges.
        
        Args:
            workshop: Workshop dictionary with status
            user_role: "organizer" or "participant"
            participant_email: Email for registration verification
        
        Returns:
            (has_access: bool, error_message: str)
        """
        # If user_role is "organizer", return (True, "")
        if user_role == "organizer":
            return True, ""
        
        # Get workshop status (default to "pending" for backward compatibility)
        status = workshop.get("status", "pending")
        
        # If workshop status is "pending", return (False, "Challenges are not available during pending status")
        if status == "pending":
            return False, "Challenges are not available during pending status"
        
        # If workshop status is "completed", return (False, "Workshop has ended, challenges are no longer available")
        if status == "completed":
            return False, "Workshop has ended, challenges are no longer available"
        
        # If workshop status is "ongoing", check registration status
        if status == "ongoing":
            # Check if participant is registered
            if participant_email and self.registration_store:
                try:
                    workshop_id = workshop.get("id")
                    registration = self.registration_store.get_by_email_and_workshop(
                        participant_email, workshop_id
                    )
                    
                    # If participant is registered, return (True, "")
                    if registration is not None:
                        return True, ""
                    
                    # If participant is not registered, return (False, "Only registered participants can view challenges")
                    return False, "Only registered participants can view challenges"
                except Exception as e:
                    return False, "Failed to verify registration status"
            else:
                # No email provided or no registration store available
                return False, "Only registered participants can view challenges"
        
        # Default case (should not reach here)
        return False, "Access denied"
