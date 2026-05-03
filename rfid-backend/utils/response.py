from flask import jsonify


def success(data: dict, status: int = 200):
    """Wraps a dict as a JSON success response."""
    return jsonify(data), status


def error(message: str, status: int = 400):
    """Wraps an error message as a JSON error response."""
    return jsonify({"error": message}), status


def server_error(message: str = "Internal server error"):
    """Shorthand for HTTP 500 responses."""
    return jsonify({"error": message}), 500
