from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Iterable, List

from .models import MenuItem, Order, OrderStatus


class Clock(ABC):
    @abstractmethod
    def now(self) -> datetime:
        raise NotImplementedError


class MenuRepository(ABC):
    @abstractmethod
    def get_by_id(self, item_id: str) -> MenuItem | None:
        raise NotImplementedError


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str) -> Order | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_status(self, status: OrderStatus) -> Iterable[Order]:
        raise NotImplementedError


class KitchenQueue(ABC):
    @abstractmethod
    def enqueue(self, order: Order, priority_score: int) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_pending(self) -> List[Order]:
        raise NotImplementedError


class AlertService(ABC):
    @abstractmethod
    def notify_new_order(self, order_id: str, table_id: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def notify_deadline_risk(self, order_id: str, minutes_remaining: int) -> None:
        raise NotImplementedError
