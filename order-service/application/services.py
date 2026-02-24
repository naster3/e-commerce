"""
Application Services - Casos de uso del sistema
"""
from typing import List, Optional, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session
import math

from domain.entities import Order, OrderItem, Customer
from domain.value_objects import OrderId, Money, Email, Address, OrderStatus
from domain.exceptions import DomainException
from infrastructure.payment import PaymentProvider
from infrastructure.shipping import ShippingProvider
from .dto import CreateOrderRequest, OrderResponse, OrderListResponse
from .unit_of_work import UnitOfWork


class OrderService:
    """
    Servicio de aplicación para Orders
    Orquesta casos de uso y coordina entre dominio e infraestructura
    """
    
    def __init__(
        self,
        payment_provider: PaymentProvider,
        shipping_provider: ShippingProvider
    ):
        self.payment_provider = payment_provider
        self.shipping_provider = shipping_provider
    
    def create_order(
        self,
        request: CreateOrderRequest,
        uow: UnitOfWork
    ) -> OrderResponse:
        """
        Caso de uso: Crear una nueva orden
        """
        # Crear entidades de dominio
        items = [
            OrderItem(
                sku=item.sku,
                name=item.name,
                quantity=item.quantity,
                unit_price=Money(item.unitPrice, "USD")
            )
            for item in request.items
        ]
        
        customer = Customer(
            email=Email(request.customer.email),
            name=request.customer.name
        )
        
        shipping_address = Address(
            street=request.shippingAddress.street,
            city=request.shippingAddress.city,
            state=request.shippingAddress.state,
            zipCode=request.shippingAddress.zipCode,
            country=request.shippingAddress.country,
            phone=request.shippingAddress.phone
        )
        
        billing_address = Address(
            street=request.billingAddress.street,
            city=request.billingAddress.city,
            state=request.billingAddress.state,
            zipCode=request.billingAddress.zipCode,
            country=request.billingAddress.country,
            phone=request.billingAddress.phone
        )
        
        # Crear orden (aggregate root)
        order = Order(
            order_id=Order.generate_id(),
            customer=customer,
            items=items,
            shipping_address=shipping_address,
            billing_address=billing_address,
            payment_method=request.paymentMethod
        )
        
        # Ejecutar lógica de negocio
        order.place()
        
        # Persistir orden y eventos en misma transacción
        uow.orders.save(order)
        uow.outbox.save_events(order.get_domain_events())
        
        return self._to_response(order)
    
    def get_order(self, order_id: str, db: Session) -> Optional[OrderResponse]:
        """Obtiene una orden por ID"""
        uow = UnitOfWork(db)
        order = uow.orders.find_by_id(OrderId(order_id))
        
        if not order:
            return None
        
        return self._to_response(order)
    
    def list_orders(
        self,
        db: Session,
        status: Optional[str] = None,
        customer_email: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> OrderListResponse:
        """Lista órdenes con filtros y paginación"""
        uow = UnitOfWork(db)
        
        # Convertir status string a enum si existe
        status_enum = OrderStatus(status) if status else None
        
        # Obtener órdenes
        orders, total = uow.orders.find_all(
            status=status_enum,
            customer_email=customer_email,
            page=page,
            page_size=page_size
        )
        
        # Calcular total de páginas
        total_pages = math.ceil(total / page_size)
        
        return OrderListResponse(
            orders=[self._to_response(order) for order in orders],
            total=total,
            page=page,
            pageSize=page_size,
            totalPages=total_pages
        )
    
    def pay_order(self, order_id: str, uow: UnitOfWork) -> OrderResponse:
        """
        Caso de uso: Procesar pago de una orden
        """
        # Obtener orden
        order = uow.orders.find_by_id(OrderId(order_id))
        if not order:
            raise ValueError("Orden no encontrada")
        
        # Procesar pago con provider
        payment_result = self.payment_provider.charge(
            amount=order.total.amount,
            currency=order.total.currency,
            payment_method=order.payment_method,
            metadata={'order_id': order.id.value}
        )
        
        if not payment_result.success:
            raise Exception(f"Pago falló: {payment_result.message}")
        
        # Actualizar dominio
        order.pay({'transaction_id': payment_result.transaction_id})
        
        # Persistir
        uow.orders.save(order)
        uow.outbox.save_events(order.get_domain_events())
        
        return self._to_response(order)
    
    def ship_order(
        self,
        order_id: str,
        uow: UnitOfWork,
        carrier: Optional[str] = None
    ) -> OrderResponse:
        """
        Caso de uso: Enviar una orden
        """
        # Obtener orden
        order = uow.orders.find_by_id(OrderId(order_id))
        if not order:
            raise ValueError("Orden no encontrada")
        
        # Crear envío con provider
        shipping_result = self.shipping_provider.create_shipment(
            order_id=order.id.value,
            shipping_address=order.to_dict()['shippingAddress'],
            items=[item.to_dict() for item in order.items],
            metadata={'customer_email': order.customer.email.value}
        )
        
        if not shipping_result.success:
            raise Exception(f"Envío falló: {shipping_result.message}")
        
        # Actualizar dominio
        order.ship(
            tracking_number=shipping_result.tracking_number,
            carrier=carrier or shipping_result.carrier
        )
        
        # Persistir
        uow.orders.save(order)
        uow.outbox.save_events(order.get_domain_events())
        
        return self._to_response(order)
    
    def cancel_order(
        self,
        order_id: str,
        uow: UnitOfWork,
        reason: Optional[str] = None
    ) -> OrderResponse:
        """
        Caso de uso: Cancelar una orden
        """
        # Obtener orden
        order = uow.orders.find_by_id(OrderId(order_id))
        if not order:
            raise ValueError("Orden no encontrada")
        
        # Cancelar (validaciones en dominio)
        order.cancel(reason or "Cancelada por el cliente")
        
        # Persistir
        uow.orders.save(order)
        uow.outbox.save_events(order.get_domain_events())
        
        return self._to_response(order)
    
    def get_order_timeline(self, order_id: str, db: Session) -> List[dict]:
        """Obtiene el timeline de eventos de una orden"""
        uow = UnitOfWork(db)
        events = uow.outbox.get_events_by_aggregate(order_id)
        return events
    
    def _to_response(self, order: Order) -> OrderResponse:
        """Convierte entidad de dominio a DTO de respuesta"""
        order_dict = order.to_dict()
        return OrderResponse(**order_dict)
