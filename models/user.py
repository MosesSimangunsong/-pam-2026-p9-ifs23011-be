from database import db_cursor


class UserModel:

    @staticmethod
    def find_by_username(username: str):
        """Return a user row dict or None."""
        with db_cursor() as cur:
            cur.execute(
                "SELECT id, username, password, created_at FROM users WHERE username = %s",
                (username,),
            )
            return cur.fetchone()

    @staticmethod
    def find_by_id(user_id: int):
        """Return a user row dict or None (password excluded)."""
        with db_cursor() as cur:
            cur.execute(
                "SELECT id, username, created_at FROM users WHERE id = %s",
                (user_id,),
            )
            return cur.fetchone()

    @staticmethod
    def to_public(user: dict) -> dict:
        """Strip sensitive fields before sending to client."""
        return {
            "id":         user["id"],
            "username":   user["username"],
            "created_at": str(user["created_at"]),
        }
