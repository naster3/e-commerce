"""Seed script to create example orders for local development."""

from __future__ import annotations

import sys
from decimal import Decimal

from domain.entities import Customer, Order, OrderItem
from domain.value_objects import Address, Email, Money, OrderId
from infrastructure.db import SessionLocal, engine
from infrastructure.models import Base
from infrastructure.outbox import OutboxRepository
from infrastructure.repositories import OrderRepository


def _build_address(*, street: str, city: str, state: str, zip_code: str, phone: str) -> Address:
    return Address(
        street=street,
        city=city,
        state=state,
        zipCode=zip_code,
        country="US",
        phone=phone,
    )


def _persist_order(order: Order, order_repo: OrderRepository, outbox_repo: OutboxRepository) -> None:
    order_repo.save(order)
    outbox_repo.save_events(order.get_domain_events())


def seed_orders() -> None:
    """Create a small set of sample orders in the local database."""

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    created_count = 0

    try:
        order_repo = OrderRepository(db)
        outbox_repo = OutboxRepository(db)

        print("Creating example orders...")

        try:
            order1 = Order(
                order_id=OrderId("ord_example_001"),
                customer=Customer(email=Email("john.doe@example.com"), name="John Doe"),
                items=[
                    OrderItem(
                        sku="SKU-TSHIRT-M",
                        name="Basic T-Shirt - Size M",
                        quantity=2,
                        unit_price=Money(Decimal("29.99"), "USD"),
                    ),
                    OrderItem(
                        sku="SKU-JEANS-32",
                        name="Blue Jeans - Size 32",
                        quantity=1,
                        unit_price=Money(Decimal("89.99"), "USD"),
                    ),
                ],
                shipping_address=_build_address(
                    street="123 Main Street",
                    city="New York",
                    state="NY",
                    zip_code="10001",
                    phone="+1-555-0100",
                ),
                billing_address=_build_address(
                    street="123 Main Street",
                    city="New York",
                    state="NY",
                    zip_code="10001",
                    phone="+1-555-0100",
                ),
                payment_method="visa_****1234",
            )
            order1.place()
            _persist_order(order1, order_repo, outbox_repo)
            db.commit()
            order1.clear_domain_events()
            created_count += 1
            print(f"Created order: {order1.id.value} total=${order1.total.amount}")
        except Exception as exc:
            db.rollback()
            print(f"Error creating order 1: {exc}")

        try:
            order2 = Order(
                order_id=OrderId("ord_example_002"),
                customer=Customer(email=Email("jane.smith@example.com"), name="Jane Smith"),
                items=[
                    OrderItem(
                        sku="SKU-LAPTOP-15",
                        name="Laptop Pro 15",
                        quantity=1,
                        unit_price=Money(Decimal("1299.99"), "USD"),
                    )
                ],
                shipping_address=_build_address(
                    street="456 Oak Avenue",
                    city="Los Angeles",
                    state="CA",
                    zip_code="90001",
                    phone="+1-555-0200",
                ),
                billing_address=_build_address(
                    street="456 Oak Avenue",
                    city="Los Angeles",
                    state="CA",
                    zip_code="90001",
                    phone="+1-555-0200",
                ),
                payment_method="mastercard_****5678",
            )
            order2.place()
            order2.pay({"transaction_id": "txn_mock_001"})
            _persist_order(order2, order_repo, outbox_repo)
            db.commit()
            order2.clear_domain_events()
            created_count += 1
            print(f"Created paid order: {order2.id.value} total=${order2.total.amount}")
        except Exception as exc:
            db.rollback()
            print(f"Error creating order 2: {exc}")

        try:
            order3 = Order(
                order_id=OrderId("ord_example_003"),
                customer=Customer(email=Email("bob.wilson@example.com"), name="Bob Wilson"),
                items=[
                    OrderItem(
                        sku="SKU-BOOK-001",
                        name="Clean Architecture",
                        quantity=1,
                        unit_price=Money(Decimal("39.99"), "USD"),
                    ),
                    OrderItem(
                        sku="SKU-BOOK-002",
                        name="Domain-Driven Design",
                        quantity=1,
                        unit_price=Money(Decimal("49.99"), "USD"),
                    ),
                ],
                shipping_address=_build_address(
                    street="789 Pine Road",
                    city="Chicago",
                    state="IL",
                    zip_code="60601",
                    phone="+1-555-0300",
                ),
                billing_address=_build_address(
                    street="789 Pine Road",
                    city="Chicago",
                    state="IL",
                    zip_code="60601",
                    phone="+1-555-0300",
                ),
                payment_method="amex_****9012",
            )
            order3.place()
            order3.pay({"transaction_id": "txn_mock_002"})
            order3.ship(tracking_number="TRK1234567890", carrier="FedEx")
            _persist_order(order3, order_repo, outbox_repo)
            db.commit()
            order3.clear_domain_events()
            created_count += 1
            print(f"Created shipped order: {order3.id.value} total=${order3.total.amount}")
        except Exception as exc:
            db.rollback()
            print(f"Error creating order 3: {exc}")

        print()
        print(f"Seed completed. Created orders: {created_count}/3")
        if created_count == 0:
            sys.exit(1)
    except Exception as exc:
        db.rollback()
        print(f"Seed failed: {exc}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_orders()
