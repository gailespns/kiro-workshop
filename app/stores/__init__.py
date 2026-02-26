"""
Workshop Management Backend - Stores Package

This package contains the persistence layer classes that handle JSON file-based
data storage for workshops, challenges, and registrations.
"""

from app.stores.workshop_store import WorkshopStore

__all__ = ['WorkshopStore']
