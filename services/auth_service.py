import hashlib
import secrets
from typing import Optional

from models.user import User
from repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self._users = user_repo

    @staticmethod
    def _hash_password(password: str, salt: Optional[str] = None) -> str:
        salt = salt or secrets.token_hex(16)
        digest = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
        return f"{salt}${digest}"

    @staticmethod
    def _verify_password(password: str, stored: str) -> bool:
        try:
            salt, _ = stored.split("$", 1)
        except ValueError:
            return False
        return secrets.compare_digest(
            stored, AuthService._hash_password(password, salt)
        )

    def register(self, username: str, email: str, password: str) -> User:
        username = username.strip()
        email = email.strip().lower()

        if len(username) < 3:
            raise ValueError("Username must be at least 3 characters.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        if self._users.username_exists(username):
            raise ValueError("Username already taken.")
        if self._users.email_exists(email):
            raise ValueError("Email already registered.")

        return self._users.create(
            username, email, self._hash_password(password)
        )

    def login(self, username: str, password: str) -> User:
        user = self._users.find_by_username(username.strip())
        if not user or not self._verify_password(password, user.password_hash):
            raise ValueError("Invalid username or password.")
        return user
