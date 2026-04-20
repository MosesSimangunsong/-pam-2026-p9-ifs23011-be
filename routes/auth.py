from flask import Blueprint, request, g
from services.auth_service import AuthService
from models.user import UserModel
from utils.decorators import jwt_required
from utils.response import success, error

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.post("/login")
def login():
    """
    POST /auth/login
    Body: { "username": "...", "password": "..." }
    """
    body = request.get_json(silent=True) or {}

    username = (body.get("username") or "").strip()
    password = (body.get("password") or "").strip()

    try:
        result = AuthService.login(username, password)
        return success(result, "Login successful")
    except ValueError as e:
        return error(str(e), 401)
    except Exception as e:
        return error("Internal server error", 500)


@auth_bp.get("/me")
@jwt_required
def me():
    """
    GET /auth/me
    Returns the currently authenticated user's profile.
    """
    user = UserModel.find_by_id(g.user["user_id"])
    if not user:
        return error("User not found", 404)
    return success(UserModel.to_public(user))
