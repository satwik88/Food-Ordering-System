from decimal import Decimal
from typing import Optional

from database.connection import DatabaseConnection
from models.order import Order, OrderStatus
from models.order_item import OrderItem


class OrderRepository:
    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def create_with_items(
        self,
        user_id: int,
        items: list[tuple[int, int, Decimal]],
    ) -> Order:
        """Create order and line items in a single transaction."""
        total = sum(unit_price * quantity for _, quantity, unit_price in items)

        with self._db.transaction() as (_, cur):
            cur.execute(
                """
                INSERT INTO orders (user_id, total_amount, status)
                VALUES (%s, %s, %s)
                """,
                (user_id, total, OrderStatus.PENDING.value),
            )
            order_id = cur.lastrowid

            for menu_item_id, quantity, unit_price in items:
                cur.execute(
                    """
                    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (order_id, menu_item_id, quantity, unit_price),
                )

        return self.find_by_id(order_id)

    def find_by_id(self, order_id: int) -> Optional[Order]:
        sql = "SELECT * FROM orders WHERE id = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (order_id,))
            row = cur.fetchone()
        if not row:
            return None
        items = self._fetch_items_for_order(order_id)
        return Order.from_row(row, items)

    def find_by_user(
        self, user_id: int, status: Optional[OrderStatus] = None
    ) -> list[Order]:
        if status:
            sql = """
                SELECT * FROM orders
                WHERE user_id = %s AND status = %s
                ORDER BY created_at DESC
            """
            params: tuple = (user_id, status.value)
        else:
            sql = """
                SELECT * FROM orders
                WHERE user_id = %s
                ORDER BY created_at DESC
            """
            params = (user_id,)

        with self._db.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

        orders = []
        for row in rows:
            items = self._fetch_items_for_order(row["id"])
            orders.append(Order.from_row(row, items))
        return orders

    def find_by_user_and_id(self, user_id: int, order_id: int) -> Optional[Order]:
        sql = "SELECT * FROM orders WHERE id = %s AND user_id = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (order_id, user_id))
            row = cur.fetchone()
        if not row:
            return None
        items = self._fetch_items_for_order(order_id)
        return Order.from_row(row, items)

    def update_status(self, order_id: int, status: OrderStatus) -> Optional[Order]:
        sql = "UPDATE orders SET status = %s WHERE id = %s"
        with self._db.cursor() as cur:
            cur.execute(sql, (status.value, order_id))
            if cur.rowcount == 0:
                return None
        return self.find_by_id(order_id)

    def _fetch_items_for_order(self, order_id: int) -> list[OrderItem]:
        sql = """
            SELECT oi.*, mi.name AS item_name
            FROM order_items oi
            JOIN menu_items mi ON mi.id = oi.menu_item_id
            WHERE oi.order_id = %s
        """
        with self._db.cursor() as cur:
            cur.execute(sql, (order_id,))
            rows = cur.fetchall()
        return [OrderItem.from_row(r) for r in rows]
