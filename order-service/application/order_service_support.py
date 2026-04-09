"""Helpers internos para mantener `OrderService` mas enfocado."""

from __future__ import annotations

import math
from typing import List

from domain.entities import Customer, Order, OrderItem
from domain.value_objects import Address, Email, Money, OrderId

from .dto import CreateOrderRequest, OrderListResponse, OrderResponse


def build_order_from_request(request: CreateOrderRequest) -> Order:
    items = [
        OrderItem(
            sku=item.sku,
            name=item.name,
            quantity=item.quantity,
            unit_price=Money(item.unitPrice, "USD"),
        )
        for item in request.items
    ]

    customer = Customer(
        email=Email(request.customer.email),
        name=request.customer.name,
    )

    shipping_address = Address(
        street=request.shippingAddress.street,
        city=request.shippingAddress.city,
        state=request.shippingAddress.state,
        zipCode=request.shippingAddress.zipCode,
        country=request.shippingAddress.country,
        phone=request.shippingAddress.phone,
    )

    billing_address = Address(
        street=request.billingAddress.street,
        city=request.billingAddress.city,
        state=request.billingAddress.state,
        zipCode=request.billingAddress.zipCode,
        country=request.billingAddress.country,
        phone=request.billingAddress.phone,
    )

    return Order(
        order_id=Order.generate_id(),
        customer=customer,
        items=items,
        shipping_address=shipping_address,
        billing_address=billing_address,
        payment_method=request.paymentMethod,
    )


def load_order_or_raise(order_id: str, uow) -> Order:
    order = uow.orders.find_by_id(OrderId(order_id))
    if not order:
        raise ValueError("Orden no encontrada")
    return order


def persist_order_and_events(order: Order, uow) -> None:
    uow.orders.save(order)
    uow.outbox.save_events(order.get_domain_events())


def to_order_response(order: Order) -> OrderResponse:
    return OrderResponse(**order.to_dict())


def build_order_list_response(
    orders: List[Order],
    *,
    total: int,
    page: int,
    page_size: int,
) -> OrderListResponse:
    total_pages = math.ceil(total / page_size)
    return OrderListResponse(
        orders=[to_order_response(order) for order in orders],
        total=total,
        page=page,
        pageSize=page_size,
        totalPages=total_pages,
    )
