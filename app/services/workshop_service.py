"""
Workshop Management Backend - WorkshopService

This module provides the WorkshopService class for implementing business logic
related to workshop management operations.
"""

from typing import Tuple
from datetime import datetime


class WorkshopService:
    """
    Implements business logic for workshop management.
    
    Coordinates validation and persistence operations, implements filtering
    and search logic, and returns standardized responses.
    """
    
    def __init__(self, workshop_store, validator):
        """
        Initialize the WorkshopService with dependencies.
        
        Args:
            workshop_store: WorkshopStore instance for data persistence
            validator: RequestValidator instance for data validation
        """
        self.workshop_store = workshop_store
        self.validator = validator
    
    def create_workshop(self, data: dict) -> Tuple[dict, int]:
        """
        Creates a new workshop.
        
        Args:
            data: Workshop data dictionary
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        # Validate input data
        is_valid, errors = self.validator.validate_workshop(data)
        
        if not is_valid:
            return {
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }, 400
        
        # Create workshop via store
        try:
            workshop = self.workshop_store.create(data)
            return {
                "success": True,
                "data": workshop
            }, 201
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to create workshop",
                "data": {}
            }, 500
    
    def get_workshop(self, workshop_id: str) -> Tuple[dict, int]:
        """
        Retrieves a workshop by ID.
        
        Args:
            workshop_id: The unique identifier of the workshop
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            workshop = self.workshop_store.get_by_id(workshop_id)
            
            if workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
            
            return {
                "success": True,
                "data": workshop
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to retrieve workshop",
                "data": {}
            }, 500

    def list_workshops(self, start_date: str = None, end_date: str = None, 
                      search: str = None) -> Tuple[dict, int]:
        """
        Lists workshops with optional filtering by date range and keyword search.
        
        Args:
            start_date: Optional ISO 8601 date (YYYY-MM-DD) for filtering
            end_date: Optional ISO 8601 date (YYYY-MM-DD) for filtering
            search: Optional keyword for case-insensitive search in title/description
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": [...]} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            # Validate date formats if provided
            if start_date and not self.validator.validate_date_format(start_date):
                return {
                    "success": False,
                    "error": "Invalid start_date format: must be ISO 8601 format (YYYY-MM-DD)",
                    "data": {}
                }, 400
            
            if end_date and not self.validator.validate_date_format(end_date):
                return {
                    "success": False,
                    "error": "Invalid end_date format: must be ISO 8601 format (YYYY-MM-DD)",
                    "data": {}
                }, 400
            
            # Get all workshops (already in creation order)
            workshops = self.workshop_store.get_all()
            
            # Apply date range filtering
            if start_date or end_date:
                workshops = self._filter_by_date_range(workshops, start_date, end_date)
            
            # Apply keyword search
            if search:
                workshops = self._filter_by_search(workshops, search)
            
            return {
                "success": True,
                "data": workshops
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to list workshops",
                "data": {}
            }, 500
    
    def _filter_by_date_range(self, workshops: list[dict], 
                             start_date: str = None, 
                             end_date: str = None) -> list[dict]:
        """
        Filters workshops by date range.
        
        Args:
            workshops: List of workshop dictionaries
            start_date: Optional start date (inclusive)
            end_date: Optional end date (inclusive)
        
        Returns:
            Filtered list of workshops
        """
        filtered = []
        
        for workshop in workshops:
            workshop_date = workshop.get("date", "")
            
            # Check start_date constraint
            if start_date and workshop_date < start_date:
                continue
            
            # Check end_date constraint
            if end_date and workshop_date > end_date:
                continue
            
            filtered.append(workshop)
        
        return filtered
    
    def _filter_by_search(self, workshops: list[dict], search: str) -> list[dict]:
        """
        Filters workshops by case-insensitive keyword search in title and description.
        
        Args:
            workshops: List of workshop dictionaries
            search: Search keyword
        
        Returns:
            Filtered list of workshops
        """
        if not search:
            return workshops
        
        search_lower = search.lower()
        filtered = []
        
        for workshop in workshops:
            title = workshop.get("title", "").lower()
            description = workshop.get("description", "").lower()
            
            if search_lower in title or search_lower in description:
                filtered.append(workshop)
        
        return filtered

    def update_workshop(self, workshop_id: str, data: dict) -> Tuple[dict, int]:
        """
        Updates an existing workshop.
        
        Args:
            workshop_id: The unique identifier of the workshop to update
            data: Updated workshop data dictionary
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        # Validate input data
        is_valid, errors = self.validator.validate_workshop(data)
        
        if not is_valid:
            return {
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }, 400
        
        # Update workshop via store
        try:
            updated_workshop = self.workshop_store.update(workshop_id, data)
            
            if updated_workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
            
            return {
                "success": True,
                "data": updated_workshop
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to update workshop",
                "data": {}
            }, 500
    
    def delete_workshop(self, workshop_id: str) -> Tuple[dict, int]:
        """
        Deletes a workshop.
        
        Args:
            workshop_id: The unique identifier of the workshop to delete
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            deleted = self.workshop_store.delete(workshop_id)
            
            if not deleted:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
            
            return {
                "success": True,
                "data": {}
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to delete workshop",
                "data": {}
            }, 500
    
    def update_status(self, workshop_id: str, status: str) -> Tuple[dict, int]:
        """
        Updates workshop status.
        
        Args:
            workshop_id: Workshop identifier
            status: New status ("pending", "ongoing", or "completed")
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            # Retrieve workshop by ID
            workshop = self.workshop_store.get_by_id(workshop_id)
            
            # Return 404 if workshop not found
            if workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
            
            # Update status field
            workshop["status"] = status
            
            # Persist to storage
            updated_workshop = self.workshop_store.update(workshop_id, workshop)
            
            # Return updated workshop data
            return {
                "success": True,
                "data": updated_workshop
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to update workshop status",
                "data": {}
            }, 500
    
    def update_signups(self, workshop_id: str, signups_enabled: bool) -> Tuple[dict, int]:
        """
        Updates signup availability.
        
        Args:
            workshop_id: Workshop identifier
            signups_enabled: Boolean flag for signup availability
        
        Returns:
            Tuple of (response_dict, status_code)
            Response format: {"success": True, "data": {...}} or 
                           {"success": False, "error": "...", "data": {}}
        """
        try:
            # Retrieve workshop by ID
            workshop = self.workshop_store.get_by_id(workshop_id)
            
            # Return 404 if workshop not found
            if workshop is None:
                return {
                    "success": False,
                    "error": "Workshop not found",
                    "data": {}
                }, 404
            
            # Update signups_enabled field
            workshop["signups_enabled"] = signups_enabled
            
            # Persist to storage
            updated_workshop = self.workshop_store.update(workshop_id, workshop)
            
            # Return updated workshop data
            return {
                "success": True,
                "data": updated_workshop
            }, 200
        except Exception as e:
            return {
                "success": False,
                "error": "Failed to update workshop signups",
                "data": {}
            }, 500
