"""
Workshop Management Backend - WorkshopStore

This module provides the WorkshopStore class for JSON file-based persistence
of workshop data. It handles file initialization, CRUD operations, and atomic writes.
"""

import json
import os
import uuid
from typing import Optional


class WorkshopStore:
    """
    Handles persistence of workshop data to a JSON file.
    
    Provides methods for creating, reading, updating, and deleting workshops
    with atomic write operations to prevent data corruption.
    """
    
    def __init__(self, file_path: str = "data/workshops.json"):
        """
        Initialize the WorkshopStore.
        
        Args:
            file_path: Path to the JSON file for storing workshops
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
    
    def _read_workshops(self) -> list[dict]:
        """
        Read all workshops from the JSON file.
        
        Returns:
            List of workshop dictionaries
        """
        with open(self.file_path, 'r') as f:
            return json.load(f)
    
    def _write_workshops(self, workshops: list[dict]):
        """
        Write workshops to the JSON file using atomic write operation.
        
        Args:
            workshops: List of workshop dictionaries to write
        """
        # Write to temporary file first
        temp_path = f"{self.file_path}.tmp"
        with open(temp_path, 'w') as f:
            json.dump(workshops, f, indent=2)
        
        # Atomic rename
        os.replace(temp_path, self.file_path)
    
    def _apply_defaults(self, workshop: dict) -> dict:
        """
        Apply default values for status and signups_enabled fields
        to support backward compatibility with existing workshops.
        
        Args:
            workshop: Workshop dictionary
        
        Returns:
            Workshop dictionary with default values applied
        """
        workshop_with_defaults = workshop.copy()
        
        if "status" not in workshop_with_defaults:
            workshop_with_defaults["status"] = "pending"
        if "signups_enabled" not in workshop_with_defaults:
            workshop_with_defaults["signups_enabled"] = True
        
        return workshop_with_defaults
    
    def create(self, workshop: dict) -> dict:
        """
        Persist a new workshop with a generated unique ID.
        
        Args:
            workshop: Workshop data dictionary (without ID)
        
        Returns:
            The created workshop with assigned ID
        """
        # Generate unique ID and apply defaults for new fields
        workshop_with_id = {**workshop, "id": str(uuid.uuid4())}
        
        # Apply default values for status and signups_enabled if not provided
        if "status" not in workshop_with_id:
            workshop_with_id["status"] = "pending"
        if "signups_enabled" not in workshop_with_id:
            workshop_with_id["signups_enabled"] = True
        
        # Read existing workshops
        workshops = self._read_workshops()
        
        # Add new workshop
        workshops.append(workshop_with_id)
        
        # Write atomically
        self._write_workshops(workshops)
        
        return workshop_with_id
    
    def get_by_id(self, workshop_id: str) -> Optional[dict]:
        """
        Retrieve a workshop by its ID.
        
        Args:
            workshop_id: The unique identifier of the workshop
        
        Returns:
            Workshop dictionary if found, None otherwise
        """
        workshops = self._read_workshops()
        
        for workshop in workshops:
            if workshop.get("id") == workshop_id:
                # Apply default values for backward compatibility
                return self._apply_defaults(workshop)
        
        return None
    
    def get_all(self) -> list[dict]:
        """
        Retrieve all workshops in creation order (oldest first).
        
        Returns:
            List of all workshop dictionaries
        """
        workshops = self._read_workshops()
        # Apply default values for backward compatibility
        return [self._apply_defaults(workshop) for workshop in workshops]
    
    def update(self, workshop_id: str, workshop: dict) -> Optional[dict]:
        """
        Update an existing workshop.
        
        Args:
            workshop_id: The unique identifier of the workshop to update
            workshop: Updated workshop data (without ID)
        
        Returns:
            Updated workshop dictionary if found, None otherwise
        """
        workshops = self._read_workshops()
        
        # Find and update the workshop
        for i, existing_workshop in enumerate(workshops):
            if existing_workshop.get("id") == workshop_id:
                # Preserve the ID and update all other fields
                updated_workshop = {**workshop, "id": workshop_id}
                workshops[i] = updated_workshop
                
                # Write atomically
                self._write_workshops(workshops)
                
                return updated_workshop
        
        return None
    
    def delete(self, workshop_id: str) -> bool:
        """
        Delete a workshop by its ID.
        
        Args:
            workshop_id: The unique identifier of the workshop to delete
        
        Returns:
            True if workshop was deleted, False if not found
        """
        workshops = self._read_workshops()
        
        # Find and remove the workshop
        for i, workshop in enumerate(workshops):
            if workshop.get("id") == workshop_id:
                workshops.pop(i)
                
                # Write atomically
                self._write_workshops(workshops)
                
                return True
        
        return False
