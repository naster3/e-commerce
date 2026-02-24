# MIT License - Shopping Cart Service
"""Pydantic schemas for cart service requests/responses."""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MoneySchema(BaseModel):
    """Schema para Money value object."""

    model_config = ConfigDict(
        json_schema_extra={"example": {"amount": "99.99", "currency": "DOP"}}
    )

    amount: Decimal = Field(..., ge=0, decimal_places=2)
    currency: str = Field(default="DOP", pattern="^[A-Z]{3}$")


class CartItemCreateSchema(BaseModel):
    """Schema para crear un item de carrito."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sku": "SHIRT-001",
                "name": "Camisa de algodon azul",
                "qty": 2,
                "unit_price": "29.99",
                "metadata": {"size": "M", "color": "blue"},
            }
        }
    )

    sku: str = Field(..., min_length=3, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    qty: int = Field(..., ge=1, le=10)
    unit_price: Decimal = Field(..., ge=0, decimal_places=2)
    metadata: Optional[dict] = Field(default_factory=dict)

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, value: str) -> str:
        return value.upper()


class CartItemUpdateSchema(BaseModel):
    """Schema para actualizar un item de carrito."""

    model_config = ConfigDict(json_schema_extra={"example": {"qty": 3}})

    qty: int = Field(..., ge=1, le=10)


class CartItemResponseSchema(BaseModel):
    """Schema para respuesta de item de carrito."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "sku": "SHIRT-001",
                "name": "Camisa de algodon azul",
                "qty": 2,
                "unit_price": {"amount": "29.99", "currency": "DOP"},
                "total": {"amount": "59.98", "currency": "DOP"},
                "metadata": {"size": "M", "color": "blue"},
            }
        },
    )

    id: UUID
    sku: str
    name: str
    qty: int
    unit_price: MoneySchema
    total: MoneySchema
    metadata: dict


class CartCreateSchema(BaseModel):
    """Schema para crear un carrito."""

    model_config = ConfigDict(
        json_schema_extra={"example": {"user_id": "user123", "currency": "DOP"}}
    )

    user_id: Optional[str] = None
    currency: str = Field(default="DOP", pattern="^[A-Z]{3}$")


class CartResponseSchema(BaseModel):
    """Schema para respuesta de carrito."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "user123",
                "currency": "DOP",
                "items": [],
                "subtotal": {"amount": "59.98", "currency": "DOP"},
                "discount_total": {"amount": "0.00", "currency": "DOP"},
                "tax_total": {"amount": "10.80", "currency": "DOP"},
                "shipping_total": {"amount": "5.00", "currency": "DOP"},
                "grand_total": {"amount": "75.78", "currency": "DOP"},
                "status": "active",
                "items_count": 2,
                "created_at": "2025-01-01T00:00:00Z",
                "updated_at": "2025-01-01T00:00:00Z",
            }
        },
    )

    id: UUID
    user_id: Optional[str]
    currency: str
    items: List[CartItemResponseSchema]
    subtotal: MoneySchema
    discount_total: MoneySchema
    tax_total: MoneySchema
    shipping_total: MoneySchema
    grand_total: MoneySchema
    status: str
    items_count: int
    created_at: datetime
    updated_at: datetime


class MergeCartsSchema(BaseModel):
    """Schema para fusionar carritos."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "source_cart_id": "123e4567-e89b-12d3-a456-426614174001"
            }
        }
    )

    source_cart_id: UUID = Field(
        ...,
        description="ID del carrito a fusionar (sera marcado como merged)",
    )


class ErrorResponseSchema(BaseModel):
    """Schema para respuesta de error."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": "CART_NOT_FOUND",
                "message": "Carrito no encontrado",
                "details": {"cart_id": "123e4567-e89b-12d3-a456-426614174000"},
            }
        }
    )

    code: str
    message: str
    details: Optional[dict] = None


class HealthResponseSchema(BaseModel):
    """Schema para respuesta de health check."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2025-01-01T00:00:00Z",
            }
        }
    )

    status: str
    version: str
    timestamp: datetime

