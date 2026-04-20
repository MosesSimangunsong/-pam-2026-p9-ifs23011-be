from flask import Blueprint, request, g
from models.recommendation import RecommendationModel
from services.gemini_service import GeminiService
from utils.decorators import jwt_required
from utils.response import success, error, paginated
from config import Config

rec_bp = Blueprint("recommendations", __name__, url_prefix="/recommendations")


# ── Generate ─────────────────────────────────────────────────────────────────

@rec_bp.post("/generate")
@jwt_required
def generate():
    """
    POST /recommendations/generate
    Body: { "mood": "sedih" }

    Calls Gemini, persists result, returns the new recommendation.
    """
    body = request.get_json(silent=True) or {}
    mood = (body.get("mood") or "").strip()

    if not mood:
        return error("Mood is required.", 400)

    if len(mood) > 100:
        return error("Mood text must be 100 characters or less.", 400)

    try:
        ai_result = GeminiService.generate_recommendation(mood)
    except RuntimeError as e:
        return error(str(e), 502)

    try:
        rec = RecommendationModel.create(
            user_id        = g.user["user_id"],
            mood           = mood,
            exercise       = ai_result["exercise"],
            activities     = ai_result["activities"],
            ai_raw_response= ai_result["raw"],
        )
    except Exception as e:
        return error("Failed to save recommendation to database.", 500)

    return success(rec, "Recommendation generated successfully", 201)


# ── List ──────────────────────────────────────────────────────────────────────

@rec_bp.get("")
@jwt_required
def list_recommendations():
    """
    GET /recommendations?page=1&per_page=10
    Returns paginated history for the authenticated user.
    """
    try:
        page     = max(1, int(request.args.get("page", 1)))
        per_page = min(
            int(request.args.get("per_page", Config.DEFAULT_PER_PAGE)),
            Config.MAX_PER_PAGE,
        )
    except ValueError:
        return error("Invalid pagination parameters.", 400)

    items, total = RecommendationModel.find_by_user(
        g.user["user_id"], page, per_page
    )
    return paginated(items, total, page, per_page)


# ── Detail ────────────────────────────────────────────────────────────────────

@rec_bp.get("/<int:rec_id>")
@jwt_required
def get_recommendation(rec_id: int):
    """GET /recommendations/:id"""
    rec = RecommendationModel.find_by_id(rec_id, g.user["user_id"])
    if not rec:
        return error("Recommendation not found.", 404)
    return success(rec)


# ── Update (notes only) ───────────────────────────────────────────────────────

@rec_bp.put("/<int:rec_id>")
@jwt_required
def update_recommendation(rec_id: int):
    """
    PUT /recommendations/:id
    Body: { "notes": "catatan saya..." }
    Only the `notes` field can be edited by the user.
    """
    body  = request.get_json(silent=True) or {}
    notes = (body.get("notes") or "").strip()

    if len(notes) > 500:
        return error("Notes must be 500 characters or less.", 400)

    rec = RecommendationModel.update_notes(rec_id, g.user["user_id"], notes)
    if not rec:
        return error("Recommendation not found.", 404)

    return success(rec, "Notes updated successfully")


# ── Delete ────────────────────────────────────────────────────────────────────

@rec_bp.delete("/<int:rec_id>")
@jwt_required
def delete_recommendation(rec_id: int):
    """DELETE /recommendations/:id"""
    deleted = RecommendationModel.delete(rec_id, g.user["user_id"])
    if not deleted:
        return error("Recommendation not found.", 404)
    return success(None, "Recommendation deleted successfully")
