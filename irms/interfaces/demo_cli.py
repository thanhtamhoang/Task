from __future__ import annotations

from irms.application.services import CreateOrderRequest, OrderService
from irms.domain.models import MenuItem, OrderLine, OrderStatus
from irms.infrastructure.in_memory import (
    InMemoryAlertService,
    InMemoryKitchenQueue,
    InMemoryMenuRepository,
    InMemoryOrderRepository,
    SystemClock,
)


def build_demo_service() -> OrderService:
    menu_repo = InMemoryMenuRepository(
        [
            MenuItem("M01", "Margherita Pizza", "grill", 12, 8.5),
            MenuItem("M02", "French Fries", "fryer", 6, 3.0),
            MenuItem("M03", "Chocolate Lava Cake", "dessert", 9, 5.0),
        ]
    )
    return OrderService(
        menu_repo=menu_repo,
        order_repo=InMemoryOrderRepository(),
        kitchen_queue=InMemoryKitchenQueue(),
        alert_service=InMemoryAlertService(),
        clock=SystemClock(),
    )


def main() -> None:
    service = build_demo_service()
    order = service.create_order(
        CreateOrderRequest(
            order_id="ORD-1001",
            table_id="T12",
            lines=[OrderLine("M01", 1), OrderLine("M02", 2, "less salt")],
            allergy_notes="no peanuts",
        )
    )
    print(f"Created order {order.order_id} with status {order.status}")

    order = service.update_order_status(order.order_id, OrderStatus.STARTED)
    order = service.update_order_status(order.order_id, OrderStatus.COOKING)
    print(f"Updated order {order.order_id} to {order.status}")


if __name__ == "__main__":
    main()
