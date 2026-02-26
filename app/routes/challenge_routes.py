"""
Workshop Management Backend - Challenge Routes

This module provides Flask routes for challenge management operations.
"""

from flask import Blueprint, request, jsonify, current_app


# Create blueprint
challenge_bp = Blueprint('challenges', __name__)


def get_challenge_service():
    """Get the challenge service from the current app context"""
    return current_app.config['challenge_service']


@challenge_bp.route('/workshops/<workshop_id>/challenges', methods=['POST'])
def create_organizer_challenge(workshop_id):
    """
    Create a challenge for a workshop (organizer).
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Expected JSON body:
    {
        "title": str,
        "description": str
    }
    
    Returns:
        201: Challenge created successfully
        400: Invalid request data or malformed JSON
        404: Workshop not found
    """
    try:
        data = request.get_json()
        
        if data is None:
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON",
                "data": {}
            }), 400
        
        challenge_service = get_challenge_service()
        response, status_code = challenge_service.create_organizer_challenge(
            workshop_id, data
        )
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400


@challenge_bp.route('/challenges', methods=['POST'])
def create_participant_challenge():
    """
    Create a challenge by a participant (limited to one per participant).
    
    Expected JSON body:
    {
        "title": str,
        "description": str,
        "participant_id": str
    }
    
    Returns:
        201: Challenge created successfully
        400: Invalid request data or malformed JSON
        403: Participant has already created a challenge
    """
    try:
        data = request.get_json()
        
        if data is None:
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON",
                "data": {}
            }), 400
        
        challenge_service = get_challenge_service()
        response, status_code = challenge_service.create_participant_challenge(data)
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400
