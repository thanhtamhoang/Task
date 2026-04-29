# Intelligent Restaurant Management System (IRMS) - Software Architecture Report

## 1) System Context
IRMS is a centralized digital platform that connects front-of-house (hosts, servers, cashiers), back-of-house (kitchen stations), and management in one workflow.

### 1.1 Objectives
- Reduce order errors and service delays.
- Coordinate FOH and kitchen in real time.
- Improve table turnover and customer satisfaction.
- Support managerial decisions with analytics and auditability.

### 1.2 Functional Requirements
1. **Digital Ordering & Menu Management**
   - Create/edit orders with customizations and allergy notes.
   - Real-time menu availability updates.
2. **Kitchen Display & Workflow**
   - Route orders to stations by dish category.
   - Prioritize queue by prep-time and SLA deadline.
   - Update status: New -> Started -> Cooking -> Ready -> Served/Cancelled.
3. **Table & Reservation**
   - Track seating state and table occupancy.
   - Handle reservations/waitlist and ETA notification.
4. **Billing & Payment**
   - Compute bill with discounts/tips/service fee.
   - Support split bills and multi-method payment.
5. **Inventory**
   - Deduct ingredients, alert low-stock.
6. **Analytics & Reports**
   - Sales trends, bottlenecks, station performance.
7. **Admin & Security**
   - RBAC, audit logs, promotion/menu config.

### 1.3 Non-Functional Requirements
- **Availability:** >= 99.9% for core services during opening hours.
- **Performance:** order placement P95 < 300ms; kitchen status update P95 < 200ms.
- **Scalability:** horizontal scaling for order and KDS services.
- **Reliability:** at-least-once delivery for order events.
- **Security:** RBAC, encrypted transport, signed audit trail.
- **Maintainability:** modular bounded contexts, dependency inversion.
- **Observability:** metrics, tracing, centralized logs.

## 2) Architecture Characteristics (Success Criteria)
- Fast and deterministic order-to-kitchen flow.
- Strong consistency for order state transitions.
- Event-driven decoupling across modules.
- Extensibility for new payment provider or new kitchen station.
- Operational transparency for manager dashboards.

## 3) Architecture Style Comparison

| Style | Pros | Cons | Fit for IRMS |
|---|---|---|---|
| Monolith | simple deployment, low ops overhead | harder to scale specific hotspots | good for MVP only |
| Layered modular monolith | maintainable boundaries, easier testing | single deployment artifact | strong choice for assignment & initial production |
| Microservices | independent scaling/deploy | complexity (DevOps, consistency) | good for large restaurant chains |
| Event-driven | decoupled workflows, async processing | debugging complexity | essential for kitchen alerts/analytics |

### Chosen Approach
**Modular monolith + event-driven integration seams**.
- Keep core transactional consistency simple.
- Emit domain events internally (or via message broker later) for analytics/notifications.

## 4) Architecture Views

## 4.1 Module View (logical)
- `Ordering`: order intake, item validation, customization.
- `Kitchen Workflow`: queue prioritization, station routing, SLA alerts.
- `Table & Reservation`: table state, waitlist, bookings.
- `Billing`: invoice, split-bill, payments.
- `Inventory`: stock levels and consumption records.
- `Analytics`: reports and KPIs.
- `Identity & Access`: RBAC and session policies.
- `Audit`: immutable critical action logs.

Dependencies:
- Ordering -> Menu Catalog, Kitchen Workflow, Audit.
- Billing -> Ordering, Promotions, Audit.
- Inventory <- Ordering/Kitchen events.
- Analytics <- events from all modules.

## 4.2 Component-and-Connector View (runtime)
- Clients: Server Tablet, Host Dashboard, KDS Screen, Manager Portal.
- API Gateway / Application API.
- Core services: Order Service, Kitchen Service, Billing Service, Reservation Service, Inventory Service.
- Data stores: OLTP DB, Cache, Event Log/Queue.
- Connectors:
  - Sync REST/gRPC for command operations.
  - Async events for order-created, status-changed, payment-completed.

## 4.3 Allocation View
- **Deployment nodes:**
  - App node(s): API + core modules.
  - DB node: PostgreSQL.
  - Queue node: RabbitMQ/Kafka (optional in phase 2).
  - Edge devices: tablets, POS terminals, KDS screens.
- **Team allocation:**
  - Team A: Ordering + Kitchen.
  - Team B: Billing + Inventory.
  - Team C: Reservation + Analytics + Admin.

## 5) Architecture Decisions (ADRs)
1. **ADR-001:** Use modular monolith first to lower operational risk.
2. **ADR-002:** Apply Clean Architecture boundaries (domain/application/infrastructure/interfaces).
3. **ADR-003:** Enforce explicit state machine for order lifecycle.
4. **ADR-004:** Abstract external dependencies through ports (repositories, alerts, payment gateways).
5. **ADR-005:** Emit domain events for analytics and inventory side-effects.

## 6) Design Principles
- Domain-first modeling.
- Explicit invariants and business rules.
- Prefer composition over inheritance.
- Dependency inversion for IO boundaries.
- Small interfaces per use-case.
- Test behavior via unit tests before integration tests.

## 7) Applying SOLID Principles
- **S (Single Responsibility):** `OrderService` handles order use-cases only; repositories only persistence.
- **O (Open/Closed):** new queue strategy or alert provider can be added by implementing ports.
- **L (Liskov):** in-memory adapters substitute interfaces without changing service behavior.
- **I (Interface Segregation):** fine-grained ports (`MenuRepository`, `KitchenQueue`, `AlertService`).
- **D (Dependency Inversion):** application service depends on abstractions, not concrete DB/UI classes.

## 8) Reflection
Applying SOLID made the IRMS design cleaner and evolvable. The biggest challenge was deciding where business rules belong (entity vs application service) and avoiding God-service growth. By enforcing SRP and ISP, each class stayed focused and testable. DIP enabled replacing infrastructure (in-memory -> SQL/message broker) without rewriting core logic. Overall, the design is modular, maintainable, and ready for extension toward microservices in later phases.
