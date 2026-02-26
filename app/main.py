"""
Workshop Management Backend - Main Application Entry Point

This module initializes and configures the Flask application for the Workshop Management Backend.
It sets up error handlers, logging, and provides the application factory.
"""

import logging
import traceback
from flask import Flask, jsonify, request
from flask_cors import CORS
from logging.handlers import RotatingFileHandler


def create_app():
    """
    Application factory function that creates and configures the Flask application.
    
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, resources={
        r"/*": {
            "origins": ["http://localhost:5173", "http://localhost:5174", "http://localhost:8080"],
            "methods": ["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type"],
            "supports_credentials": False
        }
    })
    
    # Configure logging
    setup_logging(app)
    
    # Initialize stores (single instances shared across all services)
    initialize_stores(app)
    
    # Initialize validator
    initialize_validator(app)
    
    # Initialize services with dependency injection
    initialize_services(app)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Add Content-Type validation middleware
    @app.before_request
    def validate_content_type():
        """Validate Content-Type header for POST and PUT requests"""
        if request.method in ['POST', 'PUT']:
            content_type = request.headers.get('Content-Type', '')
            if not content_type.startswith('application/json'):
                return jsonify({
                    "success": False,
                    "error": "Content-Type must be application/json",
                    "data": {}
                }), 415
    
    # Ensure all responses have JSON Content-Type
    @app.after_request
    def set_content_type(response):
        """Set Content-Type header to application/json for all responses"""
        response.headers['Content-Type'] = 'application/json'
        return response
    
    return app


def initialize_stores(app):
    """
    Initialize store instances and store them in app.config.
    Single instances are shared across all services to prevent inconsistent state.
    
    Args:
        app: Flask application instance
    """
    from app.stores.workshop_store import WorkshopStore
    from app.stores.challenge_store import ChallengeStore
    from app.stores.registration_store import RegistrationStore
    
    app.config['workshop_store'] = WorkshopStore()
    app.config['challenge_store'] = ChallengeStore()
    app.config['registration_store'] = RegistrationStore()


def initialize_validator(app):
    """
    Initialize validator instance and store it in app.config.
    
    Args:
        app: Flask application instance
    """
    from app.validators.request_validator import RequestValidator
    
    app.config['validator'] = RequestValidator()


def initialize_services(app):
    """
    Initialize service instances with dependency injection and store them in app.config.
    Services receive their dependencies (stores and validator) from app.config.
    
    Args:
        app: Flask application instance
    """
    from app.services.workshop_service import WorkshopService
    from app.services.challenge_service import ChallengeService
    from app.services.registration_service import RegistrationService
    
    # Get shared instances from app.config
    workshop_store = app.config['workshop_store']
    challenge_store = app.config['challenge_store']
    registration_store = app.config['registration_store']
    validator = app.config['validator']
    
    # Initialize services with dependency injection
    app.config['workshop_service'] = WorkshopService(workshop_store, validator)
    app.config['challenge_service'] = ChallengeService(challenge_store, workshop_store, validator, registration_store)
    app.config['registration_service'] = RegistrationService(registration_store, workshop_store, validator)


def setup_logging(app):
    """
    Configure logging to write to workshop_api.log file.
    
    Args:
        app: Flask application instance
    """
    # Create file handler
    file_handler = RotatingFileHandler(
        'workshop_api.log',
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    
    # Set logging format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.ERROR)
    
    # Add handler to app logger
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.ERROR)


def register_blueprints(app):
    """
    Register Flask blueprints for API routes.
    
    Args:
        app: Flask application instance
    """
    from app.routes.workshop_routes import workshop_bp
    from app.routes.challenge_routes import challenge_bp
    from app.routes.registration_routes import registration_bp
    
    app.register_blueprint(workshop_bp)
    app.register_blueprint(challenge_bp)
    app.register_blueprint(registration_bp)


def register_error_handlers(app):
    """
    Register global error handlers for the Flask application.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request errors"""
        app.logger.error(f"400 Bad Request: {request.method} {request.path} - {str(error)}")
        return jsonify({
            "success": False,
            "error": "Bad request",
            "data": {}
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found errors"""
        app.logger.error(f"404 Not Found: {request.method} {request.path}")
        return jsonify({
            "success": False,
            "error": "Resource not found",
            "data": {}
        }), 404
    
    @app.errorhandler(409)
    def conflict(error):
        """Handle 409 Conflict errors"""
        app.logger.error(f"409 Conflict: {request.method} {request.path} - {str(error)}")
        return jsonify({
            "success": False,
            "error": str(error),
            "data": {}
        }), 409
    
    @app.errorhandler(415)
    def unsupported_media_type(error):
        """Handle 415 Unsupported Media Type errors"""
        app.logger.error(f"415 Unsupported Media Type: {request.method} {request.path}")
        return jsonify({
            "success": False,
            "error": "Unsupported Media Type",
            "data": {}
        }), 415
    
    @app.errorhandler(500)
    def internal_server_error(error):
        """Handle 500 Internal Server Error"""
        # Log with full stack trace
        app.logger.error(
            f"500 Internal Server Error: {request.method} {request.path}\n"
            f"Request body: {request.get_data(as_text=True)}\n"
            f"Error: {str(error)}\n"
            f"Stack trace:\n{traceback.format_exc()}"
        )
        return jsonify({
            "success": False,
            "error": "Internal server error",
            "data": {}
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle all unhandled exceptions"""
        # Log with full stack trace
        app.logger.error(
            f"Unhandled Exception: {request.method} {request.path}\n"
            f"Request body: {request.get_data(as_text=True)}\n"
            f"Error: {str(error)}\n"
            f"Stack trace:\n{traceback.format_exc()}"
        )
        return jsonify({
            "success": False,
            "error": "Internal server error",
            "data": {}
        }), 500


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=3535)
