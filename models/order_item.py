from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class OrderItem:
    id: Optional[int]
    order_id: int
    menu_item_id: int
    quantity: int
    unit_price: Decimal
    item_name: Optional[str] = None

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity

    @classmethod
    def from_row(cls, row: dict) -> "OrderItem":
        return cls(
            id=row["id"],
            order_id=row["order_id"],
            menu_item_id=row["menu_item_id"],
            quantity=row["quantity"],
            unit_price=Decimal(str(row["unit_price"])),
            item_name=row.get("item_name"),
        )
