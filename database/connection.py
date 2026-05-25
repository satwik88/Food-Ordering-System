from contextlib import contextmanager
from typing import Generator, Optional

import mysql.connector
from mysql.connector import MySQLConnection
from mysql.connector.cursor import MySQLCursorDict

from config import DatabaseConfig


class DatabaseConnection:
    """Manages MySQL connections and transactions."""

    def __init__(self, config: Optional[DatabaseConfig] = None) -> None:
        self._config = config or DatabaseConfig.from_env()

    def connect(self) -> MySQLConnection:
        return mysql.connector.connect(
            host=self._config.host,
            port=self._config.port,
            user=self._config.user,
            password=self._config.password,
            database=self._config.database,
            autocommit=False,
        )

    @contextmanager
    def cursor(self) -> Generator[MySQLCursorDict, None, None]:
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    @contextmanager
    def transaction(self) -> Generator[tuple[MySQLConnection, MySQLCursorDict], None, None]:
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        try:
            yield conn, cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()
