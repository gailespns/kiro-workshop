"""
Workshop Management Backend - ChallengeStore

This module provides the ChallengeStore class for JSON file-based persistence
of challenge data. It handles file initialization, creation operations, and atomic writes.
"""

import json
import os
import uuid
from typing import Optional


class ChallengeStore:
    """
    Handles persistence of challenge data to a JSON file.
    
    Provides methods for creating and reading challenges with atomic write
    operations to prevent data corruption.
    """
    
    def __init__(self, file_path: str = "data/challenges.json"):
        """
        Initialize the ChallengeStore.
        
        Args:
            file_path: Path to the JSON file for storing challenges
        """
        self.file_path = file_path
        self._initialize_file()
    
    def _initialize_file(self):
        """
        Initialize the JSON file with an empty array if it doesn't exist.
        Creates the directory if needed.
        """
        # Create directory if it doesn't exist
        directory = os.path.dirname(self.file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        # Create file with empty array if it doesn't exist
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump([], f)
    
    def _read_challenges(self) -> list[dict]:
        """
        Read all challenges from the JSON file.
        
        Returns:
            List of challenge dictionaries
        """
        with open(self.file_path, 'r') as f:
            return json.load(f)
    
    def _write_challenges(self, challenges: list[dict]):
        """
        Write challenges to the JSON file using atomic write operation.
        
        Args:
            challenges: List of challenge dictionaries to write
        """
        # Write to temporary file first
        temp_path = f"{self.file_path}.tmp"
        with open(temp_path, 'w') as f:
            json.dump(challenges, f, indent=2)
        
        # Atomic rename
        os.replace(temp_path, self.file_path)
    
    def create(self, challenge: dict) -> dict:
        """
        Persist a new challenge with a generated unique ID.
        
        Args:
            challenge: Challenge data dictionary (without ID)
        
        Returns:
            The created challenge with assigned ID
        """
        # Generate unique ID
        challenge_with_id = {**challenge, "id": str(uuid.uuid4())}
        
        # Read existing challenges
        challenges = self._read_challenges()
        
        # Add new challenge
        challenges.append(challenge_with_id)
        
        # Write atomically
        self._write_challenges(challenges)
        
        return challenge_with_id
    
    def get_by_participant(self, participant_id: str) -> list[dict]:
        """
        Retrieve all challenges created by a specific participant.
        
        Args:
            participant_id: The identifier of the participant
        
        Returns:
            List of challenge dictionaries created by the participant
        """
        challenges = self._read_challenges()
        
        # Filter challenges by participant_id
        participant_challenges = [
            challenge for challenge in challenges
            if challenge.get("participant_id") == participant_id
        ]
        
        return participant_challenges
    
    def get_all(self) -> list[dict]:
        """
        Retrieve all challenges.
        
        Returns:
            List of all challenge dictionaries
        """
        return self._read_challenges()
