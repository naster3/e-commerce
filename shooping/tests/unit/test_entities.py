# MIT License - Shopping Cart Service
"""
Tests para las entidades del dominio.
"""
import pytest
from decimal import Decimal

from shooping.domain import Cart, CartItem, CartStatus, Money, SKU
from shooping.domain.exceptions import (
    CurrencyMismatchException,
    InvalidQuantityException,
    MaxQuantityExceededException,
)


class TestMoney:
    """Tests para el value object Money"""
    
    def test_create_money(self):
        money = Money(Decimal("10.00"), "DOP")
        assert money.amount == Decimal("10.00")
        assert money.currency == "DOP"
    
    def test_money_addition(self):
        m1 = Money(Decimal("10.00"), "DOP")
        m2 = Money(Decimal("5.00"), "DOP")
        result = m1 + m2
        assert result.amount == Decimal("15.00")
    
    def test_money_subtraction(self):
        m1 = Money(Decimal("10.00"), "DOP")
        m2 = Money(Decimal("3.00"), "DOP")
        result = m1 - m2
        assert result.amount == Decimal("7.00")
    
    def test_money_multiplication(self):
        m = Money(Decimal("10.00"), "DOP")
        result = m * 3
        assert result.amount == Decimal("30.00")
    
    def test_money_different_currencies_raises_error(self):
        m1 = Money(Decimal("10.00"), "DOP")
        m2 = Money(Decimal("5.00"), "USD")
        with pytest.raises(ValueError):
            _ = m1 + m2


class TestSKU:
    """Tests para el value object SKU"""
    
    def test_create_sku(self):
        sku = SKU("SHIRT-001")
        assert str(sku) == "SHIRT-001"
    
    def test_sku_uppercase(self):
        sku = SKU("shirt-001")
        assert str(sku) == "SHIRT-001"
    
    def test_invalid_sku_raises_error(self):
        with pytest.raises(ValueError):
            SKU("")
        with pytest.raises(ValueError):
            SKU("AB")


class TestCartItem:
    """Tests para la entidad CartItem"""
    
    def test_create_cart_item(self):
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        assert str(item.sku) == "SHIRT-001"
        assert item.qty == 2
        assert item.total.amount == Decimal("59.98")
    
    def test_cart_item_with_zero_quantity_raises_error(self):
        with pytest.raises(InvalidQuantityException):
            CartItem(
                sku=SKU("SHIRT-001"),
                name="Camisa azul",
                qty=0,
                unit_price=Money(Decimal("29.99"), "DOP")
            )
    
    def test_cart_item_exceeds_max_quantity_raises_error(self):
        with pytest.raises(MaxQuantityExceededException):
            CartItem(
                sku=SKU("SHIRT-001"),
                name="Camisa azul",
                qty=11,
                unit_price=Money(Decimal("29.99"), "DOP")
            )
    
    def test_update_quantity(self):
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        item.update_quantity(5)
        assert item.qty == 5
        assert item.total.amount == Decimal("149.95")


class TestCart:
    """Tests para la entidad Cart"""
    
    def test_create_empty_cart(self):
        cart = Cart()
        assert len(cart.items) == 0
        assert cart.status == CartStatus.ACTIVE
        assert cart.subtotal.amount == Decimal("0.00")
    
    def test_add_item_to_cart(self):
        cart = Cart()
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        cart.add_item(item)
        
        assert len(cart.items) == 1
        assert cart.subtotal.amount == Decimal("59.98")
    
    def test_add_same_item_increases_quantity(self):
        cart = Cart()
        item1 = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        item2 = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=3,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        
        cart.add_item(item1)
        cart.add_item(item2)
        
        assert len(cart.items) == 1
        assert cart.items[0].qty == 5
        assert cart.subtotal.amount == Decimal("149.95")
    
    def test_remove_item_from_cart(self):
        cart = Cart()
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        cart.add_item(item)
        
        removed = cart.remove_item(item.id)
        assert removed is True
        assert len(cart.items) == 0
    
    def test_add_item_with_different_currency_raises_error(self):
        cart = Cart(currency="DOP")
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "USD")
        )
        
        with pytest.raises(CurrencyMismatchException):
            cart.add_item(item)
    
    def test_grand_total_with_taxes(self):
        cart = Cart()
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("100.00"), "DOP")
        )
        cart.add_item(item)
        
        # Agregar impuestos (ITBIS 18%)
        cart.tax_total = Money(Decimal("36.00"), "DOP")
        
        assert cart.subtotal.amount == Decimal("200.00")
        assert cart.tax_total.amount == Decimal("36.00")
        assert cart.grand_total.amount == Decimal("236.00")
    
    def test_merge_carts(self):
        cart1 = Cart()
        cart2 = Cart()
        
        item1 = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        item2 = CartItem(
            sku=SKU("PANTS-001"),
            name="Pantalón negro",
            qty=1,
            unit_price=Money(Decimal("49.99"), "DOP")
        )
        
        cart1.add_item(item1)
        cart2.add_item(item2)
        
        cart1.merge_with(cart2)
        
        assert len(cart1.items) == 2
        assert cart1.subtotal.amount == Decimal("109.97")
    
    def test_can_checkout_with_items(self):
        cart = Cart()
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        cart.add_item(item)
        
        assert cart.can_checkout() is True
    
    def test_cannot_checkout_empty_cart(self):
        cart = Cart()
        assert cart.can_checkout() is False
    
    def test_mark_as_checked_out(self):
        cart = Cart()
        item = CartItem(
            sku=SKU("SHIRT-001"),
            name="Camisa azul",
            qty=2,
            unit_price=Money(Decimal("29.99"), "DOP")
        )
        cart.add_item(item)
        
        cart.mark_as_checked_out()
        assert cart.status == CartStatus.CHECKED_OUT
