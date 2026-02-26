"""
Workshop Management Backend - RegistrationStore

This module provides the RegistrationStore class for JSON file-based persistence
of registration data. It handles file initialization, creation operations, and atomic writes.
"""

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Optional


class RegistrationStore:
    """
    Handles persistence of registration data to a JSON file.
    
    Provides methods for creating and reading registrations with atomic write
    operations to prevent data corruption.
    """
    
    def __init__(self, file_path: str = "data/registrations.json"):
        """
        Initialize the RegistrationStore.
        
        Args:
            file_path: Path to the JSON file for storing registrations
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
    
    def _read_registrations(self) -> list[dict]:
        """
        Read all registrations from the JSON file.
        
        Returns:
            List of registration dictionaries
        """
        with open(self.file_path, 'r') as f:
            return json.load(f)
    
    def _write_registrations(self, registrations: list[dict]):
        """
        Write registrations to the JSON file using atomic write operation.
        
        Args:
            registrations: List of registration dictionaries to write
        """
        # Write to temporary file first
        temp_path = f"{self.file_path}.tmp"
        with open(temp_path, 'w') as f:
            json.dump(registrations, f, indent=2)
        
        # Atomic rename
        os.replace(temp_path, self.file_path)
    
    def create(self, registration: dict) -> dict:
        """
        Persist a new registration with a generated unique ID and timestamp.
        
        Args:
            registration: Registration data dictionary (without ID and timestamp)
        
        Returns:
            The created registration with assigned ID and registered_at timestamp
        """
        # Generate unique ID and add timestamp
        registration_with_id = {
            **registration,
            "id": str(uuid.uuid4()),
            "registered_at": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        }
        
        # Read existing registrations
        registrations = self._read_registrations()
        
        # Add new registration
        registrations.append(registration_with_id)
        
        # Write atomically
        self._write_registrations(registrations)
        
        return registration_with_id
    
    def get_by_workshop(self, workshop_id: str) -> list[dict]:
        """
        Retrieve all registrations for a specific workshop.
        
        Args:
            workshop_id: The unique identifier of the workshop
        
        Returns:
            List of registration dictionaries for the workshop
        """
        registrations = self._read_registrations()
        
        # Filter registrations by workshop_id
        workshop_registrations = [
            registration for registration in registrations
            if registration.get("workshop_id") == workshop_id
        ]
        
        return workshop_registrations
    
    def get_by_email_and_workshop(self, email: str, workshop_id: str) -> Optional[dict]:
        """
        Check if a participant is already registered for a workshop.
        
        Args:
            email: The participant's email address
            workshop_id: The unique identifier of the workshop
        
        Returns:
            Registration dictionary if found, None otherwise
        """
        registrations = self._read_registrations()
        
        # Find registration matching both email and workshop_id
        for registration in registrations:
            if (registration.get("participant_email") == email and
                registration.get("workshop_id") == workshop_id):
                return registration
        
        return None
    
    def get_all(self) -> list[dict]:
        """
        Retrieve all registrations.
        
        Returns:
            List of all registration dictionaries
        """
        return self._read_registrations()
