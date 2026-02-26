"""
Workshop Management Backend - Workshop Routes

This module provides Flask routes for workshop management operations.
"""

from flask import Blueprint, request, jsonify, current_app


# Create blueprint
workshop_bp = Blueprint('workshops', __name__)


def get_workshop_service():
    """Get the workshop service from the current app context"""
    return current_app.config['workshop_service']


@workshop_bp.route('/workshops', methods=['POST'])
def create_workshop():
    """
    Create a new workshop.
    
    Expected JSON body:
    {
        "title": str,
        "description": str (optional),
        "date": str (ISO 8601),
        "time": str,
        "duration": int,
        "location": str (optional),
        "capacity": int,
        "instructor": str (optional),
        "delivery_mode": str ("online", "face-to-face", or "hybrid")
    }
    
    Returns:
        201: Workshop created successfully
        400: Invalid request data or malformed JSON
    """
    try:
        data = request.get_json()
        
        if data is None:
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON",
                "data": {}
            }), 400
        
        workshop_service = get_workshop_service()
        response, status_code = workshop_service.create_workshop(data)
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400


@workshop_bp.route('/workshops', methods=['GET'])
def list_workshops():
    """
    List all workshops with optional filtering.
    
    Query parameters:
        start_date (optional): ISO 8601 date (YYYY-MM-DD)
        end_date (optional): ISO 8601 date (YYYY-MM-DD)
        search (optional): Keyword for title/description search
    
    Returns:
        200: List of workshops (may be empty)
        400: Invalid query parameters
    """
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    search = request.args.get('search')
    
    workshop_service = get_workshop_service()
    response, status_code = workshop_service.list_workshops(
        start_date=start_date,
        end_date=end_date,
        search=search
    )
    return jsonify(response), status_code


@workshop_bp.route('/workshops/<workshop_id>', methods=['GET'])
def get_workshop(workshop_id):
    """
    Get a specific workshop by ID.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Returns:
        200: Workshop data
        404: Workshop not found
    """
    workshop_service = get_workshop_service()
    response, status_code = workshop_service.get_workshop(workshop_id)
    return jsonify(response), status_code


@workshop_bp.route('/workshops/<workshop_id>', methods=['PUT'])
def update_workshop(workshop_id):
    """
    Update an existing workshop.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Expected JSON body:
    {
        "title": str,
        "description": str (optional),
        "date": str (ISO 8601),
        "time": str,
        "duration": int,
        "location": str (optional),
        "capacity": int,
        "instructor": str (optional),
        "delivery_mode": str ("online", "face-to-face", or "hybrid")
    }
    
    Returns:
        200: Workshop updated successfully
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
        
        workshop_service = get_workshop_service()
        response, status_code = workshop_service.update_workshop(workshop_id, data)
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400


@workshop_bp.route('/workshops/<workshop_id>', methods=['DELETE'])
def delete_workshop(workshop_id):
    """
    Delete a workshop.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Returns:
        200: Workshop deleted successfully
        404: Workshop not found
    """
    workshop_service = get_workshop_service()
    response, status_code = workshop_service.delete_workshop(workshop_id)
    return jsonify(response), status_code


@workshop_bp.route('/workshops/<workshop_id>/status', methods=['PATCH'])
def update_workshop_status(workshop_id):
    """
    Update workshop status.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Expected JSON body:
    {
        "status": str ("pending", "ongoing", or "completed")
    }
    
    Returns:
        200: Workshop status updated successfully
        400: Invalid status value or malformed JSON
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
        
        # Extract status from request body
        status = data.get("status")
        
        # Get validator from app context
        validator = current_app.config['validator']
        
        # Validate status
        is_valid, errors = validator.validate_status(status)
        
        if not is_valid:
            return jsonify({
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }), 400
        
        # Call service to update status
        workshop_service = get_workshop_service()
        response, status_code = workshop_service.update_status(workshop_id, status)
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400


@workshop_bp.route('/workshops/<workshop_id>/signups', methods=['PATCH'])
def update_workshop_signups(workshop_id):
    """
    Update workshop signup availability.
    
    Args:
        workshop_id: The unique identifier of the workshop
    
    Expected JSON body:
    {
        "signups_enabled": bool
    }
    
    Returns:
        200: Workshop signups updated successfully
        400: Invalid signups_enabled value or malformed JSON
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
        
        # Extract signups_enabled from request body
        signups_enabled = data.get("signups_enabled")
        
        # Get validator from app context
        validator = current_app.config['validator']
        
        # Validate signups_enabled
        is_valid, errors = validator.validate_signups_enabled(signups_enabled)
        
        if not is_valid:
            return jsonify({
                "success": False,
                "error": "; ".join(errors),
                "data": {}
            }), 400
        
        # Call service to update signups
        workshop_service = get_workshop_service()
        response, status_code = workshop_service.update_signups(workshop_id, signups_enabled)
        return jsonify(response), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON",
            "data": {}
        }), 400
