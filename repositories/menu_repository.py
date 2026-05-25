from typing import Optional

from database.connection import DatabaseConnection
from models.menu_item import MenuItem


class MenuRepository:
    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def find_all_available(self) -> list[MenuItem]:
        sql = """
            SELECT * FROM menu_items
            WHERE available = 1
            ORDER BY category, name
        """
        with self._db.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        return [MenuItem.from_row(r) for r in rows]

    def find_by_category(self, category: str) -> list[MenuItem]:
        sql = """
            SELECT * FROM menu_items
            WHERE available = 1 AND LOWER(category) = LOWER(%s)
            ORDER BY name
        """
        with self._db.cursor() as cur:
            cur.execute(sql, (category,))
            rows = cur.fetchall()
        return [MenuItem.from_row(r) for r in rows]

    def find_by_id(self, item_id: int) -> Optional[MenuItem]:
        sql = "SELECT * FROM menu_items WHERE id = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (item_id,))
            row = cur.fetchone()
        return MenuItem.from_row(row) if row else None

    def get_categories(self) -> list[str]:
        sql = """
            SELECT DISTINCT category FROM menu_items
            WHERE available = 1
            ORDER BY category
        """
        with self._db.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
        return [r["category"] for r in rows]
