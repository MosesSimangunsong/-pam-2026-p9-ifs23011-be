from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from config import Config
from models.user import UserModel


class AuthService:

    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        return bcrypt.checkpw(plain.encode(), hashed.encode())

    @staticmethod
    def issue_token(user_id: int, username: str) -> str:
        payload = {
            "user_id":  user_id,
            "username": username,
            "exp": datetime.now(tz=timezone.utc) + timedelta(hours=Config.JWT_EXPIRY_HOURS),
            "iat": datetime.now(tz=timezone.utc),
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm=Config.JWT_ALGORITHM)

    @staticmethod
    def login(username: str, password: str) -> dict:
        """
        Validate credentials and return token + user.
        Raises ValueError with a human-readable message on failure.
        """
        if not username or not password:
            raise ValueError("Username and password are required.")

        user = UserModel.find_by_username(username)
        if not user:
            raise ValueError("Invalid username or password.")

        if not AuthService.verify_password(password, user["password"]):
            raise ValueError("Invalid username or password.")

        token = AuthService.issue_token(user["id"], user["username"])
        return {
            "token": token,
            "user":  UserModel.to_public(user),
        }
