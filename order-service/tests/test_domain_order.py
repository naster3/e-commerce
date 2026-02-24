"""
Tests del dominio - Order entity y reglas de negocio
"""
import pytest
from decimal import Decimal

from domain.entities import Order, OrderItem, Customer
from domain.value_objects import OrderId, Money, Email, Address, OrderStatus
from domain.exceptions import (
    InvalidOrderStateTransition,
    OrderAlreadyCancelled,
    OrderCannotBeCancelled
)


def create_test_order():
    """Helper para crear una orden de prueba"""
    items = [
        OrderItem(
            sku="SKU-001",
            name="Test Product",
            quantity=2,
            unit_price=Money(Decimal("29.99"), "USD")
        )
    ]
    
    customer = Customer(
        email=Email("test@example.com"),
        name="Test Customer"
    )
    
    address = Address(
        street="123 Test St",
        city="Test City",
        state="TC",
        zipCode="12345",
        country="US"
    )
    
    order = Order(
        order_id=Order.generate_id(),
        customer=customer,
        items=items,
        shipping_address=address,
        billing_address=address,
        payment_method="credit_card"
    )
    
    return order


def test_order_creation():
    """Test: Crear una orden válida"""
    order = create_test_order()
    
    assert order.status == OrderStatus.CREATED
    assert order.total.amount == Decimal("59.98")  # 2 * 29.99
    assert len(order.items) == 1


def test_order_place():
    """Test: Colocar una orden"""
    order = create_test_order()
    order.place()
    
    assert order.status == OrderStatus.PENDING_PAYMENT
    events = order.get_domain_events()
    assert len(events) == 1
    assert events[0].__class__.__name__ == "OrderPlaced"


def test_order_pay():
    """Test: Pagar una orden"""
    order = create_test_order()
    order.place()
    order.pay({'transaction_id': 'txn_123'})
    
    assert order.status == OrderStatus.PAID
    events = order.get_domain_events()
    assert len(events) == 2  # OrderPlaced + OrderPaid


def test_order_ship():
    """Test: Enviar una orden"""
    order = create_test_order()
    order.place()
    order.pay({'transaction_id': 'txn_123'})
    order.ship(tracking_number="TRK123", carrier="DHL")
    
    assert order.status == OrderStatus.SHIPPED
    assert order.tracking_number == "TRK123"
    events = order.get_domain_events()
    assert len(events) == 3


def test_order_cancel_before_shipped():
    """Test: Cancelar orden antes de enviarla"""
    order = create_test_order()
    order.place()
    order.cancel("Cliente cambió de opinión")
    
    assert order.status == OrderStatus.CANCELLED


def test_order_cannot_cancel_after_shipped():
    """Test: No se puede cancelar después de enviada"""
    order = create_test_order()
    order.place()
    order.pay({'transaction_id': 'txn_123'})
    order.ship(tracking_number="TRK123", carrier="DHL")
    
    with pytest.raises(OrderCannotBeCancelled):
        order.cancel()


def test_order_cannot_pay_twice():
    """Test: No se puede pagar dos veces"""
    order = create_test_order()
    order.place()
    order.pay({'transaction_id': 'txn_123'})
    
    with pytest.raises(InvalidOrderStateTransition):
        order.pay({'transaction_id': 'txn_456'})


def test_order_invalid_state_transition():
    """Test: Transición de estado inválida"""
    order = create_test_order()
    
    # No se puede enviar sin pagar
    with pytest.raises(InvalidOrderStateTransition):
        order.ship(tracking_number="TRK123", carrier="DHL")


def test_order_item_subtotal():
    """Test: Cálculo de subtotal de item"""
    item = OrderItem(
        sku="SKU-001",
        name="Test",
        quantity=3,
        unit_price=Money(Decimal("10.00"), "USD")
    )
    
    assert item.subtotal.amount == Decimal("30.00")


def test_money_operations():
    """Test: Operaciones con Money value object"""
    money1 = Money(Decimal("10.00"), "USD")
    money2 = Money(Decimal("5.50"), "USD")
    
    result = money1.add(money2)
    assert result.amount == Decimal("15.50")
    
    multiplied = money1.multiply(3)
    assert multiplied.amount == Decimal("30.00")


def test_money_different_currency_addition_fails():
    """Test: No se pueden sumar monedas diferentes"""
    usd = Money(Decimal("10.00"), "USD")
    eur = Money(Decimal("10.00"), "EUR")
    
    with pytest.raises(ValueError):
        usd.add(eur)
