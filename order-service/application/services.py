"""Servicios de aplicacion del dominio de ordenes."""

from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session

from domain.entities import Order
from domain.value_objects import OrderId, OrderStatus
from infrastructure.payment import PaymentProvider
from infrastructure.shipping import ShippingProvider

from .dto import CreateOrderRequest, OrderListResponse, OrderResponse
from .order_service_support import (
    build_order_from_request,
    build_order_list_response,
    load_order_or_raise,
    persist_order_and_events,
    to_order_response,
)
from .unit_of_work import UnitOfWork


class OrderService:
    """Orquesta los casos de uso del servicio de ordenes."""

    def __init__(self, payment_provider: PaymentProvider, shipping_provider: ShippingProvider):
        self.payment_provider = payment_provider
        self.shipping_provider = shipping_provider

    def create_order(self, request: CreateOrderRequest, uow: UnitOfWork) -> OrderResponse:
        """Crea una orden, ejecuta su logica inicial y la persiste con su outbox."""

        order = build_order_from_request(request)
        order.place()
        persist_order_and_events(order, uow)
        return to_order_response(order)

    def get_order(self, order_id: str, db: Session) -> Optional[OrderResponse]:
        """Obtiene una orden por su identificador publico."""

        uow = UnitOfWork(db)
        order = uow.orders.find_by_id(OrderId(order_id))
        if not order:
            return None
        return to_order_response(order)

    def list_orders(
        self,
        db: Session,
        status: Optional[str] = None,
        customer_email: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> OrderListResponse:
        """Lista ordenes con filtros y paginacion."""

        uow = UnitOfWork(db)
        status_enum = OrderStatus(status) if status else None
        orders, total = uow.orders.find_all(
            status=status_enum,
            customer_email=customer_email,
            page=page,
            page_size=page_size,
        )
        return build_order_list_response(
            orders,
            total=total,
            page=page,
            page_size=page_size,
        )

    def pay_order(self, order_id: str, uow: UnitOfWork) -> OrderResponse:
        """Procesa el pago con el proveedor externo y refleja el resultado en dominio."""

        order = load_order_or_raise(order_id, uow)
        payment_result = self.payment_provider.charge(
            amount=order.total.amount,
            currency=order.total.currency,
            payment_method=order.payment_method,
            metadata={"order_id": order.id.value},
        )
        if not payment_result.success:
            raise Exception(f"Pago falló: {payment_result.message}")

        order.pay({"transaction_id": payment_result.transaction_id})
        persist_order_and_events(order, uow)
        return to_order_response(order)

    def ship_order(self, order_id: str, uow: UnitOfWork, carrier: Optional[str] = None) -> OrderResponse:
        """Solicita el envio al proveedor logistico y actualiza la orden."""

        order = load_order_or_raise(order_id, uow)
        shipping_result = self.shipping_provider.create_shipment(
            order_id=order.id.value,
            shipping_address=order.to_dict()["shippingAddress"],
            items=[item.to_dict() for item in order.items],
            metadata={"customer_email": order.customer.email.value},
        )
        if not shipping_result.success:
            raise Exception(f"Envío falló: {shipping_result.message}")

        order.ship(
            tracking_number=shipping_result.tracking_number,
            carrier=carrier or shipping_result.carrier,
        )
        persist_order_and_events(order, uow)
        return to_order_response(order)

    def cancel_order(self, order_id: str, uow: UnitOfWork, reason: Optional[str] = None) -> OrderResponse:
        """Cancela la orden y persiste los eventos de dominio derivados."""

        order = load_order_or_raise(order_id, uow)
        order.cancel(reason or "Cancelada por el cliente")
        persist_order_and_events(order, uow)
        return to_order_response(order)

    def get_order_timeline(self, order_id: str, db: Session) -> List[dict]:
        """Devuelve el timeline de eventos registrado para una orden."""

        uow = UnitOfWork(db)
        return uow.outbox.get_events_by_aggregate(order_id)

    def _to_response(self, order: Order) -> OrderResponse:
        """Compatibilidad interna para callers que aun usen este helper."""

        return to_order_response(order)
