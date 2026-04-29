from datetime import datetime, timedelta, timezone

import pytest

from irms.application.services import BusinessRuleViolation, CreateOrderRequest, OrderService
from irms.domain.models import MenuItem, OrderLine, OrderStatus
from irms.infrastructure.in_memory import (
    InMemoryAlertService,
    InMemoryKitchenQueue,
    InMemoryMenuRepository,
    InMemoryOrderRepository,
)


class FixedClock:
    def __init__(self, t: datetime) -> None:
        self.t = t

    def now(self) -> datetime:
        return self.t


@pytest.fixture
def setup_service() -> tuple[OrderService, InMemoryAlertService, FixedClock]:
    clock = FixedClock(datetime(2026, 4, 28, 10, 0, tzinfo=timezone.utc))
    menu = InMemoryMenuRepository(
        [
            MenuItem("M01", "Pizza", "grill", 10, 9.0),
            MenuItem("M02", "Soup", "hot", 5, 4.0),
        ]
    )
    alerts = InMemoryAlertService()
    service = OrderService(
        menu_repo=menu,
        order_repo=InMemoryOrderRepository(),
        kitchen_queue=InMemoryKitchenQueue(),
        alert_service=alerts,
        clock=clock,
    )
    return service, alerts, clock


def test_create_order_success(setup_service: tuple[OrderService, InMemoryAlertService, FixedClock]) -> None:
    service, alerts, _ = setup_service
    order = service.create_order(
        CreateOrderRequest(order_id="O1", table_id="T1", lines=[OrderLine("M01", 1), OrderLine("M02", 2)])
    )
    assert order.status == OrderStatus.NEW
    assert "NEW_ORDER:O1:TABLE:T1" in alerts.messages


def test_invalid_transition_raises(setup_service: tuple[OrderService, InMemoryAlertService, FixedClock]) -> None:
    service, _, _ = setup_service
    service.create_order(CreateOrderRequest(order_id="O2", table_id="T2", lines=[OrderLine("M01", 1)]))
    with pytest.raises(BusinessRuleViolation):
        service.update_order_status("O2", OrderStatus.SERVED)


def test_deadline_risk_detection(setup_service: tuple[OrderService, InMemoryAlertService, FixedClock]) -> None:
    service, alerts, clock = setup_service
    service.create_order(CreateOrderRequest(order_id="O3", table_id="T3", lines=[OrderLine("M01", 1)]))
    service.update_order_status("O3", OrderStatus.STARTED)
    service.update_order_status("O3", OrderStatus.COOKING)

    clock.t = clock.t + timedelta(minutes=9)
    warnings = list(service.detect_deadline_risks(threshold_minutes=2))

    assert warnings == ["O3"]
    assert any(msg.startswith("DEADLINE_RISK:O3") for msg in alerts.messages)
