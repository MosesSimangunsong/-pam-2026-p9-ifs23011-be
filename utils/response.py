from flask import jsonify


def success(data=None, message: str = "Success", status: int = 200):
    """Return a standard success JSON response."""
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status


def error(message: str = "An error occurred", status: int = 400, details=None):
    """Return a standard error JSON response."""
    payload = {"success": False, "message": message}
    if details is not None:
        payload["details"] = details
    return jsonify(payload), status


def paginated(items, total: int, page: int, per_page: int):
    """Return a paginated list response."""
    return jsonify({
        "success":   True,
        "data":      items,
        "total":     total,
        "page":      page,
        "per_page":  per_page,
        "has_more":  (page * per_page) < total,
    }), 200
