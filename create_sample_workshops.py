#!/usr/bin/env python3
"""
Script to create sample workshops in the backend database.
Makes POST requests to http://localhost:3535/workshops
"""

import requests
from datetime import datetime, timedelta

# Backend API URL
BASE_URL = "http://localhost:3535"
WORKSHOPS_ENDPOINT = f"{BASE_URL}/workshops"

# Sample workshop data
sample_workshops = [
    {
        "title": "Introduction to Python Programming",
        "description": "Learn the fundamentals of Python programming including variables, data types, control structures, and functions. Perfect for beginners with no prior coding experience.",
        "date": (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"),
        "time": "10:00",
        "duration": 180,
        "capacity": 25,
        "location": "Room 301, Tech Building",
        "instructor": "Dr. Sarah Johnson",
        "delivery_mode": "face-to-face"
    },
    {
        "title": "Advanced Web Development with Vue.js",
        "description": "Deep dive into Vue.js framework covering components, state management with Pinia, routing, and API integration. Build a complete single-page application.",
        "date": (datetime.now() + timedelta(days=21)).strftime("%Y-%m-%d"),
        "time": "14:00",
        "duration": 240,
        "capacity": 20,
        "location": "Online via Zoom",
        "instructor": "Michael Chen",
        "delivery_mode": "online"
    },
    {
        "title": "Data Science and Machine Learning Bootcamp",
        "description": "Comprehensive workshop covering data analysis, visualization, and machine learning algorithms using Python, pandas, and scikit-learn. Hands-on projects included.",
        "date": (datetime.now() + timedelta(days=28)).strftime("%Y-%m-%d"),
        "time": "09:00",
        "duration": 360,
        "capacity": 30,
        "location": "Innovation Lab & Online",
        "instructor": "Prof. Emily Rodriguez",
        "delivery_mode": "hybrid"
    }
]

def create_workshops():
    """Create sample workshops by making POST requests."""
    print("=" * 60)
    print("Creating Sample Workshops")
    print("=" * 60)
    
    created_workshops = []
    
    for i, workshop in enumerate(sample_workshops, 1):
        print(f"\n[{i}/{len(sample_workshops)}] Creating workshop: {workshop['title']}")
        print(f"    Date: {workshop['date']} at {workshop['time']}")
        print(f"    Mode: {workshop['delivery_mode']}")
        
        try:
            response = requests.post(WORKSHOPS_ENDPOINT, json=workshop, timeout=5)
            
            if response.status_code == 201:
                workshop_data = response.json()
                created_workshops.append(workshop_data)
                print(f"    ✓ Successfully created (ID: {workshop_data.get('id', 'N/A')})")
            else:
                print(f"    ✗ Failed with status {response.status_code}")
                print(f"    Response: {response.text}")
        
        except requests.exceptions.RequestException as e:
            print(f"    ✗ Error: {e}")
    
    return created_workshops

def verify_workshops():
    """Verify workshops were created by making a GET request."""
    print("\n" + "=" * 60)
    print("Verifying Created Workshops")
    print("=" * 60)
    
    try:
        response = requests.get(WORKSHOPS_ENDPOINT, timeout=5)
        
        if response.status_code == 200:
            workshops = response.json()
            
            # Handle both list and dict responses
            if isinstance(workshops, dict):
                workshops = [workshops]
            
            print(f"\n✓ Successfully retrieved {len(workshops)} workshop(s) from database\n")
            
            for workshop in workshops:
                # Handle both dict and string items
                if isinstance(workshop, str):
                    print(f"  • {workshop}")
                elif isinstance(workshop, dict):
                    print(f"  • {workshop.get('title', 'N/A')}")
                    print(f"    ID: {workshop.get('id', 'N/A')}")
                    print(f"    Date: {workshop.get('date', 'N/A')} at {workshop.get('time', 'N/A')}")
                    print(f"    Instructor: {workshop.get('instructor', 'N/A')}")
                    print(f"    Capacity: {workshop.get('capacity', 'N/A')}")
                    print(f"    Mode: {workshop.get('delivery_mode', 'N/A')}")
                print()
        else:
            print(f"✗ Failed to retrieve workshops (Status: {response.status_code})")
            print(f"Response: {response.text}")
    
    except requests.exceptions.RequestException as e:
        print(f"✗ Error: {e}")

def main():
    """Main function to run the script."""
    print("\n🚀 Workshop Creation Script")
    print(f"Target API: {BASE_URL}\n")
    
    # Create workshops
    created = create_workshops()
    
    # Verify creation
    verify_workshops()
    
    # Summary
    print("=" * 60)
    print(f"Summary: {len(created)} workshop(s) created successfully")
    print("=" * 60)

if __name__ == "__main__":
    main()
