from typing import Optional

from database.connection import DatabaseConnection
from models.user import User


class UserRepository:
    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def create(self, username: str, email: str, password_hash: str) -> User:
        sql = """
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
        """
        with self._db.cursor() as cur:
            cur.execute(sql, (username, email, password_hash))
            user_id = cur.lastrowid
        return self.find_by_id(user_id)

    def find_by_id(self, user_id: int) -> Optional[User]:
        sql = "SELECT * FROM users WHERE id = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (user_id,))
            row = cur.fetchone()
        return User.from_row(row) if row else None

    def find_by_username(self, username: str) -> Optional[User]:
        sql = "SELECT * FROM users WHERE username = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (username,))
            row = cur.fetchone()
        return User.from_row(row) if row else None

    def username_exists(self, username: str) -> bool:
        return self.find_by_username(username) is not None

    def email_exists(self, email: str) -> bool:
        sql = "SELECT 1 FROM users WHERE email = %s LIMIT 1"
        with self._db.cursor() as cur:
            cur.execute(sql, (email,))
            return cur.fetchone() is not None
