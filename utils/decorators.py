from functools import wraps
from flask import request, g
import jwt
from config import Config
from utils.response import error


def jwt_required(f):
    """
    Decorator that validates the Bearer JWT token in the
    Authorization header and stores the decoded payload in `g.user`.
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return error("Missing or invalid Authorization header", 401)

        token = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(
                token,
                Config.JWT_SECRET_KEY,
                algorithms=[Config.JWT_ALGORITHM],
            )
            g.user = payload  # { "user_id": ..., "username": ... }
        except jwt.ExpiredSignatureError:
            return error("Token has expired. Please login again.", 401)
        except jwt.InvalidTokenError:
            return error("Invalid token.", 401)

        return f(*args, **kwargs)
    return wrapper
