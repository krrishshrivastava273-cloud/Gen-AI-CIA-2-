import hmac
from functools import wraps
from flask import request, jsonify, g
from config import Config

def get_valid_api_keys():
    """
    Parses the API_KEYS environment variable.
    Supports comma-separated 'client_name:key' pairs or standalone keys.
    Returns:
        dict: { key: client_name }
    """
    keys_dict = {}
    raw_keys = Config.API_KEYS_RAW.strip() if Config.API_KEYS_RAW else ''
    if not raw_keys:
        return keys_dict

    for item in raw_keys.split(','):
        item = item.strip()
        if not item:
            continue
        if ':' in item:
            client, key = item.split(':', 1)
            keys_dict[key.strip()] = client.strip()
        else:
            keys_dict[item] = 'default_client'
    return keys_dict

def require_api_key(f):
    """
    Decorator to protect external /api/v1/* endpoints.
    Requires header: X-API-Key: <key>
    
    Security: Uses hmac.compare_digest to perform constant-time string
    comparison, preventing side-channel timing attacks.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')

        # 1. Missing header -> HTTP 401
        if not api_key:
            return jsonify({
                "success": False,
                "error": {
                    "code": "AUTH_KEY_MISSING",
                    "message": "Missing required 'X-API-Key' authentication header."
                }
            }), 401

        # 2. Validate key against configured keys using constant-time comparison
        valid_keys = get_valid_api_keys()
        matched_client = None

        for valid_key, client_name in valid_keys.items():
            if hmac.compare_digest(api_key, valid_key):
                matched_client = client_name
                break

        # 3. Invalid key -> HTTP 401
        if not matched_client:
            return jsonify({
                "success": False,
                "error": {
                    "code": "AUTH_KEY_INVALID",
                    "message": "Invalid API key provided."
                }
            }), 401

        # Attach authenticated client identity to Flask request context (g)
        g.client_name = matched_client
        return f(*args, **kwargs)

    return decorated_function
