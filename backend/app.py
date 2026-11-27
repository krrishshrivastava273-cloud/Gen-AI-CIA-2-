import uuid
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from google.genai.errors import APIError
from config import Config
from validators import validate_analyze_request
from gemini_service import analyze_code_with_gemini
from auth import require_api_key

# Configure minimal backend logging without leaking secrets
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def handle_code_analysis(data, endpoint_label="website"):
    """
    Common handler for code analysis.
    Validates input and invokes the Gemini service.
    Reused by both the website endpoint (/api/analyze) and
    the versioned external API (/api/v1/analyze).
    """
    if data is None:
        return jsonify({
            "success": False,
            "error": {
                "code": "INVALID_JSON",
                "message": "Request body must be a valid JSON object."
            }
        }), 400

    # 1. Validate code and language
    is_valid, error_resp, status_code = validate_analyze_request(data)
    if not is_valid:
        return jsonify(error_resp), status_code

    language = data['language'].strip().lower()
    code = data['code']
    analysis_id = str(uuid.uuid4())[:8]

    # 2. Call Gemini Service
    try:
        logging.info(f"[{endpoint_label}] Analyzing {language} code snippet ({len(code)} chars)...")
        result = analyze_code_with_gemini(language, code)

        return jsonify({
            "success": True,
            "analysis_id": analysis_id,
            "language": language,
            "result": result,
            "disclaimer": result.get(
                "disclaimer",
                "AI-generated complexity analysis may be an estimate and should be verified, especially for complex code."
            )
        }), 200

    except ValueError as ve:
        err_msg = str(ve)
        logging.warning(f"[{endpoint_label}] Validation or parsing error: {err_msg}")
        if "Gemini API key is not configured" in err_msg:
            return jsonify({
                "success": False,
                "error": {
                    "code": "CONFIG_ERROR",
                    "message": "Gemini API key is not configured on the backend server. Please check backend/.env."
                }
            }), 500
        return jsonify({
            "success": False,
            "error": {
                "code": "UNPROCESSABLE_ENTITY",
                "message": f"AI output could not be validated: {err_msg}"
            }
        }), 422

    except APIError as api_err:
        status = getattr(api_err, 'code', 502)
        logging.error(f"[{endpoint_label}] Gemini API returned error code {status}")
        if status == 429:
            return jsonify({
                "success": False,
                "error": {
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": "Gemini API free-tier rate limit reached. Please wait a minute before submitting again."
                }
            }), 429
        return jsonify({
            "success": False,
            "error": {
                "code": "AI_SERVICE_UNAVAILABLE",
                "message": "Gemini AI service encountered an error while processing the request. Please try again later."
            }
        }), 502

    except Exception as exc:
        logging.error(f"[{endpoint_label}] Unexpected error in analyze endpoint: {type(exc).__name__}")
        return jsonify({
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred while analyzing the code."
            }
        }), 500

def create_app():
    """Application factory for the Code Optimiser Flask backend."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable Cross-Origin Resource Sharing (CORS) for the frontend origin
    CORS(
        app,
        resources={r"/api/*": {"origins": [Config.ALLOWED_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"]}},
        supports_credentials=True
    )

    # -------------------------------------------------------------------------
    # Health Check Endpoint
    # -------------------------------------------------------------------------
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Returns service health status to verify the backend is running."""
        return jsonify({
            "status": "ok",
            "service": "code-optimiser-backend",
            "version": "1.0.0"
        }), 200

    # -------------------------------------------------------------------------
    # Website Analysis Endpoint (/api/analyze)
    # -------------------------------------------------------------------------
    @app.route('/api/analyze', methods=['POST'])
    def analyze_code_website():
        """Used by the React web frontend."""
        data = request.get_json(silent=True)
        return handle_code_analysis(data, endpoint_label="website")

    # -------------------------------------------------------------------------
    # External Export Versioned Endpoint (/api/v1/analyze)
    # -------------------------------------------------------------------------
    @app.route('/api/v1/analyze', methods=['POST'])
    @require_api_key
    def analyze_code_v1():
        """
        Versioned REST API endpoint for external applications.
        Allows other applications to programmatically analyze and optimize code.
        """
        data = request.get_json(silent=True)
        return handle_code_analysis(data, endpoint_label="v1-api")

    # -------------------------------------------------------------------------
    # Standard Error Handlers
    # -------------------------------------------------------------------------
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({
            "success": False,
            "error": {"code": "BAD_REQUEST", "message": str(e.description if hasattr(e, 'description') else e)}
        }), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({
            "success": False,
            "error": {"code": "NOT_FOUND", "message": "The requested endpoint does not exist."}
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({
            "success": False,
            "error": {"code": "METHOD_NOT_ALLOWED", "message": "HTTP method not allowed on this endpoint."}
        }), 405

    @app.errorhandler(413)
    def request_entity_too_large(e):
        return jsonify({
            "success": False,
            "error": {"code": "CODE_TOO_LONG", "message": f"Payload exceeds maximum allowed limit of {Config.MAX_CODE_CHARS} characters."}
        }), 413

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({
            "success": False,
            "error": {"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected server error occurred."}
        }), 500

    return app

app = create_app()

if __name__ == '__main__':
    print(f"Starting Flask backend on port {Config.PORT} (Debug: {Config.DEBUG})...")
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.DEBUG)
