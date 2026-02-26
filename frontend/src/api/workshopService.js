import { API_BASE_URL } from '../config.js';

/**
 * WorkshopService - API client for workshop management
 * 
 * Provides methods to interact with the workshop backend API:
 * - getWorkshops(): Fetch all workshops
 * - getWorkshop(id): Fetch a single workshop by ID
 * - registerForWorkshop(id, data): Register a participant for a workshop
 * - getChallenges(id, role, email): Fetch challenges with access control
 */
class WorkshopService {
  constructor(baseURL = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  /**
   * Fetch all workshops
   * @returns {Promise<Array>} Array of workshop objects
   */
  async getWorkshops() {
    try {
      const response = await fetch(`${this.baseURL}/workshops`);
      return await this._handleResponse(response);
    } catch (error) {
      throw this._handleError(error);
    }
  }

  /**
   * Fetch a single workshop by ID
   * @param {string} id - Workshop ID
   * @returns {Promise<Object>} Workshop object
   */
  async getWorkshop(id) {
    try {
      const response = await fetch(`${this.baseURL}/workshops/${id}`);
      return await this._handleResponse(response);
    } catch (error) {
      throw this._handleError(error);
    }
  }

  /**
   * Register a participant for a workshop
   * @param {string} id - Workshop ID
   * @param {Object} data - Registration data (participant_name, participant_email)
   * @returns {Promise<Object>} Registration object
   */
  async registerForWorkshop(id, data) {
    try {
      const response = await fetch(`${this.baseURL}/workshops/${id}/registrations`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      return await this._handleResponse(response);
    } catch (error) {
      throw this._handleError(error);
    }
  }

  /**
   * Create a new workshop
   * @param {Object} data - Workshop data
   * @returns {Promise<Object>} Created workshop object
   */
  async createWorkshop(data) {
    try {
      const response = await fetch(`${this.baseURL}/workshops`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(data),
      });
      return await this._handleResponse(response);
    } catch (error) {
      throw this._handleError(error);
    }
  }

  /**
   * Fetch challenges for a workshop with access control
   * @param {string} id - Workshop ID
   * @param {string} role - User role ('organizer' or 'participant')
   * @param {string} email - Participant email for registration verification
   * @returns {Promise<Array>} Array of challenge objects
   */
  async getChallenges(id, role = 'participant', email = null) {
    try {
      const params = new URLSearchParams();
      if (role) {
        params.append('user_role', role);
      }
      if (email) {
        params.append('participant_email', email);
      }

      const queryString = params.toString();
      const url = queryString 
        ? `${this.baseURL}/workshops/${id}/challenges?${queryString}`
        : `${this.baseURL}/workshops/${id}/challenges`;

      const response = await fetch(url);
      return await this._handleResponse(response);
    } catch (error) {
      throw this._handleError(error);
    }
  }

  /**
   * Handle API response and parse JSON
   * @private
   * @param {Response} response - Fetch API response object
   * @returns {Promise<any>} Parsed response data
   * @throws {Error} If response is not ok or JSON parsing fails
   */
  async _handleResponse(response) {
    const contentType = response.headers.get('content-type');
    
    // Check if response has JSON content
    if (contentType && contentType.includes('application/json')) {
      const data = await response.json();
      
      // If response is not ok, throw error with API message
      if (!response.ok) {
        const errorMessage = data.error || `HTTP ${response.status}: ${response.statusText}`;
        const error = new Error(errorMessage);
        error.status = response.status;
        error.data = data;
        throw error;
      }
      
      // Return the data field from successful API response
      return data.data;
    }
    
    // Handle non-JSON responses
    if (!response.ok) {
      const error = new Error(`HTTP ${response.status}: ${response.statusText}`);
      error.status = response.status;
      throw error;
    }
    
    // For successful non-JSON responses, return empty object
    return {};
  }

  /**
   * Format error messages for display
   * @private
   * @param {Error} error - Error object
   * @returns {Error} Formatted error with user-friendly message
   */
  _handleError(error) {
    // Network errors (fetch failed)
    if (error instanceof TypeError && error.message.includes('fetch')) {
      const networkError = new Error('Unable to connect to server');
      networkError.originalError = error;
      return networkError;
    }
    
    // API errors (already formatted by _handleResponse)
    if (error.status) {
      return error;
    }
    
    // Other errors
    const formattedError = new Error(error.message || 'An unexpected error occurred');
    formattedError.originalError = error;
    return formattedError;
  }
}

// Export a singleton instance
export default new WorkshopService();
