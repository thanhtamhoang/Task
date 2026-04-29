from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from irms.domain.models import Order, OrderLine, OrderStatus
from irms.domain.ports import AlertService, Clock, KitchenQueue, MenuRepository, OrderRepository


class BusinessRuleViolation(Exception):
    pass


@dataclass(frozen=True)
class CreateOrderRequest:
    order_id: str
    table_id: str
    lines: List[OrderLine]
    allergy_notes: str = ""


class OrderService:
    """Application service for order intake and kitchen routing."""

    def __init__(
        self,
        menu_repo: MenuRepository,
        order_repo: OrderRepository,
        kitchen_queue: KitchenQueue,
        alert_service: AlertService,
        clock: Clock,
    ) -> None:
        self._menu_repo = menu_repo
        self._order_repo = order_repo
        self._kitchen_queue = kitchen_queue
        self._alert_service = alert_service
        self._clock = clock

    def create_order(self, request: CreateOrderRequest) -> Order:
        if not request.lines:
            raise BusinessRuleViolation("Order must contain at least one line item")

        total_prep_minutes = 0
        for line in request.lines:
            if line.quantity <= 0:
                raise BusinessRuleViolation(f"Invalid quantity for item {line.item_id}")

            menu_item = self._menu_repo.get_by_id(line.item_id)
            if not menu_item:
                raise BusinessRuleViolation(f"Unknown menu item: {line.item_id}")
            if not menu_item.is_available:
                raise BusinessRuleViolation(f"Menu item unavailable: {menu_item.name}")
            total_prep_minutes += menu_item.prep_time_minutes * line.quantity

        created_at = self._clock.now()
        order = Order(
            order_id=request.order_id,
            table_id=request.table_id,
            created_at=created_at,
            lines=request.lines,
            allergy_notes=request.allergy_notes,
        )
        order.update_status(OrderStatus.NEW, created_at)

        self._order_repo.save(order)
        self._kitchen_queue.enqueue(order, priority_score=self._priority_from_prep_time(total_prep_minutes))
        self._alert_service.notify_new_order(order.order_id, order.table_id)
        return order

    def update_order_status(self, order_id: str, new_status: OrderStatus) -> Order:
        order = self._order_repo.get_by_id(order_id)
        if not order:
            raise BusinessRuleViolation(f"Order not found: {order_id}")

        self._validate_transition(order.status, new_status)
        order.update_status(new_status, self._clock.now())
        self._order_repo.save(order)
        return order

    def detect_deadline_risks(self, threshold_minutes: int = 3) -> Iterable[str]:
        warnings: List[str] = []
        now = self._clock.now()
        for order in self._order_repo.list_by_status(OrderStatus.COOKING):
            elapsed = int((now - order.created_at).total_seconds() / 60)
            if elapsed >= (self._estimated_order_prep_time(order) - threshold_minutes):
                minutes_remaining = max(self._estimated_order_prep_time(order) - elapsed, 0)
                self._alert_service.notify_deadline_risk(order.order_id, minutes_remaining)
                warnings.append(order.order_id)
        return warnings

    def _estimated_order_prep_time(self, order: Order) -> int:
        total = 0
        for line in order.lines:
            item = self._menu_repo.get_by_id(line.item_id)
            if item:
                total += item.prep_time_minutes * line.quantity
        return max(total, 1)

    @staticmethod
    def _priority_from_prep_time(total_prep_minutes: int) -> int:
        # Lower prep time -> higher priority score
        return max(1, 120 - total_prep_minutes)

    @staticmethod
    def _validate_transition(current: OrderStatus, nxt: OrderStatus) -> None:
        valid = {
            OrderStatus.NEW: {OrderStatus.STARTED, OrderStatus.CANCELLED},
            OrderStatus.STARTED: {OrderStatus.COOKING, OrderStatus.CANCELLED},
            OrderStatus.COOKING: {OrderStatus.READY_TO_SERVE, OrderStatus.CANCELLED},
            OrderStatus.READY_TO_SERVE: {OrderStatus.SERVED},
            OrderStatus.SERVED: set(),
            OrderStatus.CANCELLED: set(),
        }
        if nxt not in valid[current]:
            raise BusinessRuleViolation(f"Invalid status transition: {current} -> {nxt}")
