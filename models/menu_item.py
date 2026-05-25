from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class MenuItem:
    id: Optional[int]
    name: str
    description: str
    price: Decimal
    category: str
    available: bool = True
    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: dict) -> "MenuItem":
        return cls(
            id=row["id"],
            name=row["name"],
            description=row.get("description") or "",
            price=Decimal(str(row["price"])),
            category=row["category"],
            available=bool(row["available"]),
            created_at=row.get("created_at"),
        )
