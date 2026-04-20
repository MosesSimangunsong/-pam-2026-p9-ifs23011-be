import json
from database import db_cursor


class RecommendationModel:

    @staticmethod
    def create(user_id: int, mood: str, exercise: list, activities: list,
               ai_raw_response: str) -> dict:
        with db_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO recommendations
                    (user_id, mood, exercise, activities, ai_raw_response)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING *
                """,
                (
                    user_id,
                    mood,
                    json.dumps(exercise, ensure_ascii=False),
                    json.dumps(activities, ensure_ascii=False),
                    ai_raw_response,
                ),
            )
            return RecommendationModel._parse(cur.fetchone())

    @staticmethod
    def find_by_user(user_id: int, page: int, per_page: int) -> tuple:
        """Return (list_of_items, total_count)."""
        offset = (page - 1) * per_page
        with db_cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) as cnt FROM recommendations WHERE user_id = %s",
                (user_id,),
            )
            total = cur.fetchone()["cnt"]

            cur.execute(
                """
                SELECT * FROM recommendations
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                (user_id, per_page, offset),
            )
            rows = [RecommendationModel._parse(r) for r in cur.fetchall()]
        return rows, total

    @staticmethod
    def find_by_id(rec_id: int, user_id: int):
        """Return one recommendation that belongs to the user, or None."""
        with db_cursor() as cur:
            cur.execute(
                "SELECT * FROM recommendations WHERE id = %s AND user_id = %s",
                (rec_id, user_id),
            )
            row = cur.fetchone()
        return RecommendationModel._parse(row) if row else None

    @staticmethod
    def update_notes(rec_id: int, user_id: int, notes: str) -> dict | None:
        with db_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE recommendations
                SET notes = %s
                WHERE id = %s AND user_id = %s
                RETURNING *
                """,
                (notes, rec_id, user_id),
            )
            row = cur.fetchone()
        return RecommendationModel._parse(row) if row else None

    @staticmethod
    def delete(rec_id: int, user_id: int) -> bool:
        with db_cursor(commit=True) as cur:
            cur.execute(
                "DELETE FROM recommendations WHERE id = %s AND user_id = %s RETURNING id",
                (rec_id, user_id),
            )
            return cur.fetchone() is not None

    # ── Private helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _parse(row) -> dict:
        """Convert DB row to a clean dict, deserialising JSON fields."""
        if row is None:
            return None
        d = dict(row)
        d["exercise"]   = json.loads(d["exercise"])   if isinstance(d["exercise"], str)   else d["exercise"]
        d["activities"] = json.loads(d["activities"]) if isinstance(d["activities"], str) else d["activities"]
        d["created_at"] = str(d["created_at"])
        d["updated_at"] = str(d["updated_at"])
        return d
