from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from models.order_item import OrderItem


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

    @property
    def label(self) -> str:
        return self.value.capitalize()

    def can_transition_to(self, new_status: "OrderStatus") -> bool:
        allowed = _STATUS_TRANSITIONS.get(self, set())
        return new_status in allowed

    @classmethod
    def all_values(cls) -> list["OrderStatus"]:
        return list(cls)


_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.COMPLETED, OrderStatus.CANCELLED},
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}


@dataclass
class Order:
    id: Optional[int]
    user_id: int
    total_amount: Decimal
    status: OrderStatus
    created_at: Optional[datetime] = None
    items: list[OrderItem] = field(default_factory=list)

    @classmethod
    def from_row(cls, row: dict, items: Optional[list[OrderItem]] = None) -> "Order":
        return cls(
            id=row["id"],
            user_id=row["user_id"],
            total_amount=Decimal(str(row["total_amount"])),
            status=OrderStatus(row["status"]),
            created_at=row.get("created_at"),
            items=items or [],
        )
