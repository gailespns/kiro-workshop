"""
Workshop Management Backend - Registration Routes

This module provides Flask routes for registration management operations.
"""

from flask import Blueprint, request, jsonify, current_app


# Create blueprint
registration_bp = Blueprint('registrations', __name__)


def get_registration_service():
    """Get the registration service from the current app context"""
    return current_app.config['registration_service']


@registration_bp.route('/workshops/<workshop_id>/registrations', methods=['POST'])
def create_registration(workshop_id):
    """
    Register a participant for a workshop.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Expected JSON body:
    {
        "participant_name": str,
        "participant_email": str
    }
    
    Returns:
        201: Registration created successfully
        400: Invalid request data or malformed JSON
        404: Workshop not found
        409: Duplicate registration or workshop at full capacity
    """
    try:
        data = request.get_json()
        
        if data is None:
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON",
                "data": {}
            }), 400
        
        registration_service = get_registration_service()
        response, status_code = registration_service.create_registration(
            workshop_id, data
        )
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400


@registration_bp.route('/registrations', methods=['GET'])
def list_registrations():
    """
    List all registrations.
    
    Returns:
        200: List of registrations (may be empty)
    """
    registration_service = get_registration_service()
    response, status_code = registration_service.list_registrations()
    return jsonify(response), status_code
