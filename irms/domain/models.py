from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List


class OrderStatus(str, Enum):
    NEW = "NEW"
    STARTED = "STARTED"
    COOKING = "COOKING"
    READY_TO_SERVE = "READY_TO_SERVE"
    SERVED = "SERVED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class MenuItem:
    item_id: str
    name: str
    station: str
    prep_time_minutes: int
    price: float
    is_available: bool = True


@dataclass(frozen=True)
class OrderLine:
    item_id: str
    quantity: int
    special_instructions: str = ""


@dataclass
class Order:
    order_id: str
    table_id: str
    created_at: datetime
    lines: List[OrderLine]
    allergy_notes: str = ""
    status: OrderStatus = OrderStatus.NEW
    status_history: Dict[OrderStatus, datetime] = field(default_factory=dict)

    def update_status(self, status: OrderStatus, at: datetime) -> None:
        self.status = status
        self.status_history[status] = at
