/**
 * API client for SMS Spam Detector backend.
 * All HTTP calls go through this module.
 * Base URL from import.meta.env.VITE_API_URL (defaults to '/api' via Vite proxy).
 */

const API_BASE = import.meta.env.VITE_API_URL || '/api';

async function request(endpoint, options = {}) {
  const url = `${API_BASE}${endpoint}`;

  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  };

  if (config.body && typeof config.body === 'object') {
    config.body = JSON.stringify(config.body);
  }

  const response = await fetch(url, config);

  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const errorData = await response.json();
      detail = errorData.detail || detail;
    } catch {
      // Use default detail
    }
    throw new Error(detail);
  }

  return response.json();
}

export const api = {
  /**
   * Classify a single SMS message.
   * @param {string} text - The message to classify (1-2000 chars)
   * @returns {Promise<Object>} Prediction result
   */
  predict: (text) => request('/predict', {
    method: 'POST',
    body: { text },
  }),

  /**
   * Get model metadata.
   * @returns {Promise<Object>} Model info
   */
  getModelInfo: () => request('/model-info'),

  /**
   * Get example messages grouped by category.
   * @returns {Promise<{examples: Array}>} Examples list
   */
  getExamples: () => request('/examples'),

  /**
   * Health check.
   * @returns {Promise<Object>} Health status
   */
  health: () => request('/health'),
};

export default api;