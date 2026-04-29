from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Iterable, List, Tuple

from irms.domain.models import MenuItem, Order, OrderStatus
from irms.domain.ports import AlertService, Clock, KitchenQueue, MenuRepository, OrderRepository


class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class InMemoryMenuRepository(MenuRepository):
    def __init__(self, seed: Iterable[MenuItem] | None = None) -> None:
        self._items: Dict[str, MenuItem] = {i.item_id: i for i in (seed or [])}

    def get_by_id(self, item_id: str) -> MenuItem | None:
        return self._items.get(item_id)


class InMemoryOrderRepository(OrderRepository):
    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)

    def list_by_status(self, status: OrderStatus) -> Iterable[Order]:
        return [order for order in self._orders.values() if order.status == status]


class InMemoryKitchenQueue(KitchenQueue):
    def __init__(self) -> None:
        self._entries: List[Tuple[int, Order]] = []

    def enqueue(self, order: Order, priority_score: int) -> None:
        self._entries.append((priority_score, order))
        self._entries.sort(key=lambda x: x[0], reverse=True)

    def list_pending(self) -> List[Order]:
        return [order for _, order in self._entries]


class InMemoryAlertService(AlertService):
    def __init__(self) -> None:
        self.messages: List[str] = []

    def notify_new_order(self, order_id: str, table_id: str) -> None:
        self.messages.append(f"NEW_ORDER:{order_id}:TABLE:{table_id}")

    def notify_deadline_risk(self, order_id: str, minutes_remaining: int) -> None:
        self.messages.append(f"DEADLINE_RISK:{order_id}:{minutes_remaining}m")
