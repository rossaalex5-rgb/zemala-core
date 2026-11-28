import os
import hmac
from functools import wraps
from flask import request, jsonify

MAX_REQUEST_SIZE = 64 * 1024

OBSERVE_REQUIRED_FIELDS = {
    "event_type": str,
    "timestamp": str,
    "source": str,
    "payload": dict,
}


def configure_bridge_security(app):
    app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_SIZE


def require_api_token(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        expected = os.environ.get("ZEMALA_API_TOKEN")

        if not expected:
            return jsonify({
                "error": "Server authentication unavailable"
            }), 503

        supplied = request.headers.get("Authorization", "")

        if not supplied.startswith("Bearer "):
            return jsonify({"error": "Unauthorized"}), 401

        token = supplied[7:]

        if not token or not hmac.compare_digest(expected, token):
            return jsonify({"error": "Unauthorized"}), 401

        return func(*args, **kwargs)

    return wrapper


def validate_observe(data):
    if not isinstance(data, dict):
        return False

    if not set(OBSERVE_REQUIRED_FIELDS.keys()).issubset(data.keys()):
        return False

    for field, expected_type in OBSERVE_REQUIRED_FIELDS.items():
        if type(data[field]) is not expected_type:
            return False

    for field in ("event_type", "timestamp", "source"):
        if not data[field].strip():
            return False

    return True


def validate_observe_request():
    if not request.is_json:
        return None, (jsonify({"error": "JSON required"}), 400)

    data = request.get_json(silent=True)

    if not validate_observe(data):
        return None, (jsonify({"error": "Invalid JSON schema"}), 400)

    return data, None

