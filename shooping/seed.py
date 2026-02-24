# MIT License - Shopping Cart Service
"""
Script para poblar la base de datos con datos de ejemplo.
"""
from decimal import Decimal
from uuid import uuid4

from shooping.app import app
from domain import Cart, CartItem, Money, SKU
from infrastructure import db_config, SQLAlchemyUnitOfWork


def seed_sample_carts():
    """Crea carritos de ejemplo"""
    print("Seeding base de datos con carritos de ejemplo...")
    
    with app.app_context():
        db_config.create_tables()
        
        uow = SQLAlchemyUnitOfWork(db_config.SessionLocal)
        
        # Carrito 1: Usuario autenticado con varios items
        with uow:
            cart1 = Cart(user_id="user_123", currency="DOP")
            
            # Agregar items
            cart1.add_item(CartItem(
                sku=SKU("SHIRT-001"),
                name="Camisa de algodón azul",
                qty=2,
                unit_price=Money(Decimal("899.00"), "DOP"),
                metadata={"size": "M", "color": "blue"}
            ))
            
            cart1.add_item(CartItem(
                sku=SKU("PANTS-001"),
                name="Pantalón de mezclilla negro",
                qty=1,
                unit_price=Money(Decimal("1499.00"), "DOP"),
                metadata={"size": "32", "color": "black"}
            ))
            
            cart1.add_item(CartItem(
                sku=SKU("SHOES-001"),
                name="Zapatos deportivos blancos",
                qty=1,
                unit_price=Money(Decimal("2499.00"), "DOP"),
                metadata={"size": "42", "color": "white"}
            ))
            
            # Calcular impuestos (ITBIS 18%)
            cart1.tax_total = Money(
                cart1.subtotal.amount * Decimal("0.18"),
                cart1.currency
            )
            
            uow.carts.save(cart1)
            uow.commit()
            print(f"✓ Carrito 1 creado: {cart1.id}")
            print(f"  - Items: {len(cart1.items)}")
            print(f"  - Subtotal: {cart1.subtotal}")
            print(f"  - ITBIS (18%): {cart1.tax_total}")
            print(f"  - Total: {cart1.grand_total}")
        
        # Carrito 2: Carrito anónimo simple
        with uow:
            cart2 = Cart(user_id=None, currency="DOP")
            
            cart2.add_item(CartItem(
                sku=SKU("DRESS-001"),
                name="Vestido floral verano",
                qty=1,
                unit_price=Money(Decimal("1299.00"), "DOP"),
                metadata={"size": "S", "color": "floral"}
            ))
            
            uow.carts.save(cart2)
            uow.commit()
            print(f"✓ Carrito 2 creado: {cart2.id}")
        
        # Carrito 3: Carrito con múltiples items del mismo tipo
        with uow:
            cart3 = Cart(user_id="user_456", currency="DOP")
            
            cart3.add_item(CartItem(
                sku=SKU("TSHIRT-001"),
                name="Camiseta básica blanca",
                qty=5,
                unit_price=Money(Decimal("399.00"), "DOP"),
                metadata={"size": "L", "color": "white"}
            ))
            
            # Calcular impuestos
            cart3.tax_total = Money(
                cart3.subtotal.amount * Decimal("0.18"),
                cart3.currency
            )
            
            uow.carts.save(cart3)
            uow.commit()
            print(f"✓ Carrito 3 creado: {cart3.id}")
    
    print("\n✅ Seeding completado!")
    print("\nPuedes probar la API con estos carritos:")
    print("- GET http://localhost:5000/api/v1/health")
    print("- POST http://localhost:5000/api/v1/carts")


if __name__ == "__main__":
    seed_sample_carts()
