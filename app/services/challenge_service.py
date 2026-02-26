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
    
    def __init__(self, challenge_store, workshop_store, validator):
        """
        Initialize the ChallengeService with dependencies.
        
        Args:
            challenge_store: ChallengeStore instance for data persistence
            workshop_store: WorkshopStore instance for workshop validation
            validator: RequestValidator instance for data validation
        """
        self.challenge_store = challenge_store
        self.workshop_store = workshop_store
        self.validator = validator
    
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
