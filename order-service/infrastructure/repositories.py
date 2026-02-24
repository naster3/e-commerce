"""
Repositorios - Patrón Repository para acceso a datos
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import json
from decimal import Decimal
from datetime import datetime, UTC

from domain.entities import Order, OrderItem, Customer
from domain.value_objects import OrderId, Money, Email, Address, OrderStatus
from .models import OrderModel, OrderItemModel


class OrderRepository:
    """Repositorio para Order aggregate"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def save(self, order: Order) -> None:
        """Guarda o actualiza una orden"""
        # Buscar si ya existe
        existing = self.db.query(OrderModel).filter(
            OrderModel.id == order.id.value
        ).first()
        
        if existing:
            # Actualizar
            self._update_model(existing, order)
        else:
            # Crear nuevo
            order_model = self._to_model(order)
            self.db.add(order_model)
    
    def find_by_id(self, order_id: OrderId) -> Optional[Order]:
        """Encuentra una orden por su ID"""
        model = self.db.query(OrderModel).filter(
            OrderModel.id == order_id.value
        ).first()
        
        if not model:
            return None
        
        return self._to_entity(model)
    
    def find_all(
        self, 
        status: Optional[OrderStatus] = None,
        customer_email: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Order], int]:
        """
        Encuentra órdenes con filtros y paginación
        Retorna: (lista de órdenes, total de registros)
        """
        query = self.db.query(OrderModel)
        
        # Filtros
        if status:
            query = query.filter(OrderModel.status == status.value)
        if customer_email:
            query = query.filter(OrderModel.customer_email.ilike(f"%{customer_email}%"))
        
        # Total antes de paginar
        total = query.count()
        
        # Paginación
        offset = (page - 1) * page_size
        models = query.order_by(OrderModel.created_at.desc()).offset(offset).limit(page_size).all()
        
        # Convertir a entidades
        orders = [self._to_entity(model) for model in models]
        
        return orders, total
    
    def exists(self, order_id: OrderId) -> bool:
        """Verifica si existe una orden"""
        return self.db.query(
            self.db.query(OrderModel).filter(OrderModel.id == order_id.value).exists()
        ).scalar()
    
    def _to_model(self, order: Order) -> OrderModel:
        """Convierte entidad a modelo de persistencia"""
        model = OrderModel(
            id=order.id.value,
            status=order.status.value,
            customer_email=order.customer.email.value,
            customer_name=order.customer.name,
            shipping_address=json.dumps({
                'street': order.shipping_address.street,
                'city': order.shipping_address.city,
                'state': order.shipping_address.state,
                'zipCode': order.shipping_address.zipCode,
                'country': order.shipping_address.country,
                'phone': order.shipping_address.phone
            }),
            billing_address=json.dumps({
                'street': order.billing_address.street,
                'city': order.billing_address.city,
                'state': order.billing_address.state,
                'zipCode': order.billing_address.zipCode,
                'country': order.billing_address.country,
                'phone': order.billing_address.phone
            }),
            payment_method=order.payment_method,
            currency=order.total.currency,
            total=order.total.amount,
            tracking_number=order.tracking_number,
            created_at=order.created_at,
            updated_at=order.updated_at
        )
        
        # Items
        for item in order.items:
            item_model = OrderItemModel(
                sku=item.sku,
                name=item.name,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                subtotal=item.subtotal.amount
            )
            model.items.append(item_model)
        
        return model
    
    def _update_model(self, model: OrderModel, order: Order) -> None:
        """Actualiza un modelo existente con datos de la entidad"""
        setattr(model, "status", order.status.value)
        setattr(model, "tracking_number", order.tracking_number)
        setattr(model, "updated_at", order.updated_at)
        # Los items no se actualizan (son inmutables una vez creados)
    
    def _to_entity(self, model: OrderModel) -> Order:
        """Convierte modelo de persistencia a entidad de dominio"""
        # Parse addresses
        shipping_raw = getattr(model, "shipping_address", "{}")
        billing_raw = getattr(model, "billing_address", "{}")
        order_id_raw = getattr(model, "id", "")
        currency_raw = getattr(model, "currency", "USD")
        payment_method_raw = getattr(model, "payment_method", "")
        customer_email_raw = getattr(model, "customer_email", "")
        customer_name_raw = getattr(model, "customer_name", "")
        created_at_raw = getattr(model, "created_at", None)
        order_id_value = order_id_raw if isinstance(order_id_raw, str) else str(order_id_raw)
        currency_value = currency_raw if isinstance(currency_raw, str) else str(currency_raw)
        payment_method_value = (
            payment_method_raw if isinstance(payment_method_raw, str) else str(payment_method_raw)
        )
        customer_email_value = (
            customer_email_raw if isinstance(customer_email_raw, str) else str(customer_email_raw)
        )
        customer_name_value = customer_name_raw if isinstance(customer_name_raw, str) else str(customer_name_raw)
        created_at_value = created_at_raw if isinstance(created_at_raw, datetime) else datetime.now(UTC)
        shipping_data = json.loads(shipping_raw if isinstance(shipping_raw, str) else str(shipping_raw))
        billing_data = json.loads(billing_raw if isinstance(billing_raw, str) else str(billing_raw))
        
        # Crear items
        items = [
            OrderItem(
                sku=item.sku,
                name=item.name,
                quantity=item.quantity,
                unit_price=Money(Decimal(str(item.unit_price)), currency_value)
            )
            for item in model.items
        ]
        
        # Crear order
        order = Order(
            order_id=OrderId(order_id_value),
            customer=Customer(
                email=Email(customer_email_value),
                name=customer_name_value
            ),
            items=items,
            shipping_address=Address(**shipping_data),
            billing_address=Address(**billing_data),
            payment_method=payment_method_value,
            created_at=created_at_value
        )
        
        # Restaurar estado
        model_status = getattr(model, "status", OrderStatus.CREATED.value)
        status_value = model_status if isinstance(model_status, str) else str(model_status)
        order.status = OrderStatus(status_value)
        updated_at_raw = getattr(model, "updated_at", None)
        tracking_number_raw = getattr(model, "tracking_number", None)
        order.updated_at = updated_at_raw if isinstance(updated_at_raw, datetime) else order.created_at
        order.tracking_number = tracking_number_raw if isinstance(tracking_number_raw, str) else None
        
        return order
