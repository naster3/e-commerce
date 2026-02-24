"""
Script de seed para crear órdenes de ejemplo
"""
import sys
from decimal import Decimal
from datetime import datetime

from infrastructure.db import SessionLocal, engine
from infrastructure.models import Base
from domain.entities import Order, OrderItem, Customer
from domain.value_objects import OrderId, Money, Email, Address
from infrastructure.repositories import OrderRepository
from infrastructure.outbox import OutboxRepository


def seed_orders():
    """Crea órdenes de ejemplo en la base de datos"""
    
    # Crear tablas si no existen
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    orders_created = 0
    
    try:
        order_repo = OrderRepository(db)
        outbox_repo = OutboxRepository(db)
        
        print("🌱 Creando órdenes de ejemplo...")
        
        # Orden 1: Recién creada
        try:
            order1 = Order(
                order_id=OrderId("ord_example_001"),
                customer=Customer(
                    email=Email("john.doe@example.com"),
                    name="John Doe"
                ),
                items=[
                    OrderItem(
                        sku="SKU-TSHIRT-M",
                        name="Camiseta Básica - Talla M",
                        quantity=2,
                        unit_price=Money(Decimal("29.99"), "USD")
                    ),
                    OrderItem(
                        sku="SKU-JEANS-32",
                        name="Jeans Azul - Talla 32",
                        quantity=1,
                        unit_price=Money(Decimal("89.99"), "USD")
                    )
                ],
                shipping_address=Address(
                    street="123 Main Street",
                    city="New York",
                    state="NY",
                    zipCode="10001",
                    country="US",
                    phone="+1-555-0100"
                ),
                billing_address=Address(
                    street="123 Main Street",
                    city="New York",
                    state="NY",
                    zipCode="10001",
                    country="US",
                    phone="+1-555-0100"
                ),
                payment_method="visa_****1234"
            )
            order1.place()
            order_repo.save(order1)
            outbox_repo.save_events(order1.get_domain_events())
            db.commit()  # ✅ Commit inmediato
            order1.clear_domain_events()  # Limpiar eventos después del commit
            orders_created += 1
            print(f"✓ Orden creada: {order1.id.value} - Total: ${order1.total.amount}")
        except Exception as e:
            print(f"❌ Error creando orden 1: {e}")
            db.rollback()
        
        # Orden 2: Pagada
        try:
            order2 = Order(
                order_id=OrderId("ord_example_002"),
                customer=Customer(
                    email=Email("jane.smith@example.com"),
                    name="Jane Smith"
                ),
                items=[
                    OrderItem(
                        sku="SKU-LAPTOP-15",
                        name="Laptop Pro 15 pulgadas",
                        quantity=1,
                        unit_price=Money(Decimal("1299.99"), "USD")
                    )
                ],
                shipping_address=Address(
                    street="456 Oak Avenue",
                    city="Los Angeles",
                    state="CA",
                    zipCode="90001",
                    country="US",
                    phone="+1-555-0200"
                ),
                billing_address=Address(
                    street="456 Oak Avenue",
                    city="Los Angeles",
                    state="CA",
                    zipCode="90001",
                    country="US",
                    phone="+1-555-0200"
                ),
                payment_method="mastercard_****5678"
            )
            order2.place()
            order2.pay({'transaction_id': 'txn_mock_001'})
            order_repo.save(order2)
            outbox_repo.save_events(order2.get_domain_events())
            db.commit()  # ✅ Commit inmediato
            order2.clear_domain_events()  # Limpiar eventos después del commit
            orders_created += 1
            print(f"✓ Orden pagada: {order2.id.value} - Total: ${order2.total.amount}")
        except Exception as e:
            print(f"❌ Error creando orden 2: {e}")
            db.rollback()
        
        # Orden 3: Enviada
        try:
            order3 = Order(
                order_id=OrderId("ord_example_003"),
                customer=Customer(
                    email=Email("bob.wilson@example.com"),
                    name="Bob Wilson"
                ),
                items=[
                    OrderItem(
                        sku="SKU-BOOK-001",
                        name="Clean Architecture Book",
                        quantity=1,
                        unit_price=Money(Decimal("39.99"), "USD")
                    ),
                    OrderItem(
                        sku="SKU-BOOK-002",
                        name="Domain-Driven Design Book",
                        quantity=1,
                        unit_price=Money(Decimal("49.99"), "USD")
                    )
                ],
                shipping_address=Address(
                    street="789 Pine Road",
                    city="Chicago",
                    state="IL",
                    zipCode="60601",
                    country="US",
                    phone="+1-555-0300"
                ),
                billing_address=Address(
                    street="789 Pine Road",
                    city="Chicago",
                    state="IL",
                    zipCode="60601",
                    country="US",
                    phone="+1-555-0300"
                ),
                payment_method="amex_****9012"
            )
            order3.place()
            order3.pay({'transaction_id': 'txn_mock_002'})
            order3.ship(tracking_number="TRK1234567890", carrier="FedEx")
            order_repo.save(order3)
            outbox_repo.save_events(order3.get_domain_events())
            db.commit()  # ✅ Commit inmediato
            order3.clear_domain_events()  # Limpiar eventos después del commit
            orders_created += 1
            print(f"✓ Orden enviada: {order3.id.value} - Total: ${order3.total.amount}")
        except Exception as e:
            print(f"❌ Error creando orden 3: {e}")
            db.rollback()
        
        print(f"\n✅ Seed completado!")
        print(f"Total de órdenes creadas: {orders_created}/3")
        
        if orders_created == 0:
            print("⚠️  No se creó ninguna orden")
            sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Error general durante seed: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == '__main__':
    seed_orders()