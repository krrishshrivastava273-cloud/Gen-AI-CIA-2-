/**
 * Frontend API Service
 * Communicates with the live Flask backend at http://localhost:5001.
 *
 * This service directly calls the Flask backend.
 * If the backend is not running or returns an error, it throws a clear descriptive
 * error so the user is accurately notified on screen.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';

/**
 * Check if the backend is reachable via GET /api/health.
 */
export async function checkBackendHealth() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`, {
      method: 'GET'
    });
    return response.ok;
  } catch (err) {
    return false;
  }
}

/**
 * Send code to the Flask backend for validation and analysis.
 * Removed synthetic fallback so real backend status is strictly enforced.
 */
export async function analyzeCode(language, code) {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 25000); // 25s timeout for AI analysis

    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ language, code }),
      signal: controller.signal
    });

    clearTimeout(timeoutId);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      // Backend returned an error response (e.g. 400, 413, 500)
      const errorMsg =
        data.error?.message ||
        `Backend returned HTTP status ${response.status} (${response.statusText})`;
      throw new Error(errorMsg);
    }

    if (!data.success || !data.result) {
      throw new Error('Backend response did not contain a valid result.');
    }

    return data.result;
  } catch (err) {
    if (err.name === 'AbortError') {
      throw new Error('Request timed out: Flask backend did not respond within 10 seconds.');
    }

    // Network error when backend is offline or unreachable
    if (
      err.message.includes('Failed to fetch') ||
      err.message.includes('NetworkError') ||
      err.message.includes('Load failed')
    ) {
      throw new Error(
        `Cannot connect to backend at ${API_BASE_URL}. Please ensure the Flask server is running (python3 app.py).`
      );
    }

    // Propagate the specific backend error message
    throw err;
  }
}
