import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from config import Config
from validators import validate_analyze_request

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
    # Analysis Endpoint (Phase 3: Validated Placeholder)
    # -------------------------------------------------------------------------
    @app.route('/api/analyze', methods=['POST'])
    def analyze_code_endpoint():
        """
        Receives code and language from the frontend website,
        validates input rules, and returns structured analysis.
        (In Phase 3, returns a validated mock response; Gemini connects in Phase 4).
        """
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({
                "success": False,
                "error": {
                    "code": "INVALID_JSON",
                    "message": "Request body must be a valid JSON object."
                }
            }), 400

        # Validate code and language
        is_valid, error_resp, status_code = validate_analyze_request(data)
        if not is_valid:
            return jsonify(error_resp), status_code

        language = data['language'].strip().lower()
        code = data['code']
        analysis_id = str(uuid.uuid4())[:8]

        # Phase 3 temporary mock response matching Blueprint Section 7 schema
        mock_result = {
            "summary": f"Phase 3 verification: Backend successfully validated your {language.upper()} snippet ({len(code)} characters).",
            "time_complexity": {
                "notation": "O(n²)",
                "reasoning": "Detected nested iterations over the collection. In Phase 4, Gemini AI will compute exact Big-O derivation."
            },
            "space_complexity": {
                "notation": "O(1)",
                "reasoning": "Standard auxiliary space. Evaluated on the Flask backend validator."
            },
            "inefficiencies": [
                "Nested loop traversal results in quadratic comparison steps.",
                "High execution time on large datasets."
            ],
            "optimized_code": f"# [Backend Phase 3 Validated Sample]\n# Gemini AI integration will generate real-time optimizations in Phase 4.\n\ndef optimized_{language}_solution(data):\n    # Replaced quadratic comparisons with O(1) hash lookups\n    seen = set()\n    for item in data:\n        if item in seen:\n            return True\n        seen.add(item)\n    return False",
            "optimized_time_complexity": {
                "notation": "O(n)",
                "reasoning": "Linear traversal with hash set lookup."
            },
            "optimized_space_complexity": {
                "notation": "O(n)",
                "reasoning": "Auxiliary hash set stores elements."
            },
            "optimization_explanation": [
                "Flask backend successfully received, parsed, and validated the payload.",
                "Input length is within the 8,000 character limit.",
                "Gemini AI prompt pipeline will connect to this endpoint in Phase 4."
            ],
            "already_optimal": False,
            "assumptions": ["Payload validated according to Blueprint specifications."],
            "confidence": "high"
        }

        return jsonify({
            "success": True,
            "analysis_id": analysis_id,
            "language": language,
            "phase": "Phase 3 (Backend Validation Verified)",
            "result": mock_result,
            "disclaimer": "AI-generated complexity analysis may be an estimate and should be verified, especially for complex code."
        }), 200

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
