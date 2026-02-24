"""
DTOs - Data Transfer Objects para la capa de aplicación
"""
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import List, Optional
from decimal import Decimal


class AddressDTO(BaseModel):
    """DTO para dirección"""
    street: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1)
    state: str = Field(..., min_length=1)
    zipCode: str = Field(..., min_length=1)
    country: str = Field(..., min_length=2, max_length=3)
    phone: Optional[str] = None


class OrderItemDTO(BaseModel):
    """DTO para item de orden"""
    sku: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)
    unitPrice: Decimal = Field(..., gt=0)


class CustomerDTO(BaseModel):
    """DTO para cliente"""
    email: EmailStr
    name: str = Field(..., min_length=1)


class CreateOrderRequest(BaseModel):
    """Request para crear una orden"""
    customer: CustomerDTO
    items: List[OrderItemDTO] = Field(..., min_length=1)
    shippingAddress: AddressDTO
    billingAddress: AddressDTO
    paymentMethod: str = Field(..., min_length=1)
    
    @field_validator('items')
    @classmethod
    def validate_items_not_empty(cls, v):
        if not v:
            raise ValueError('La orden debe tener al menos un item')
        return v


class OrderResponse(BaseModel):
    """Response con información de orden"""
    id: str
    status: str
    currency: str
    total: float
    customer: CustomerDTO
    shippingAddress: AddressDTO
    billingAddress: AddressDTO
    items: List[dict]
    paymentMethod: str
    trackingNumber: Optional[str] = None
    createdAt: str
    updatedAt: str


class OrderListResponse(BaseModel):
    """Response para lista de órdenes"""
    orders: List[OrderResponse]
    total: int
    page: int
    pageSize: int
    totalPages: int


class PayOrderRequest(BaseModel):
    """Request para marcar orden como pagada"""
    paymentConfirmation: Optional[str] = None


class ShipOrderRequest(BaseModel):
    """Request para marcar orden como enviada"""
    carrier: Optional[str] = None


class CancelOrderRequest(BaseModel):
    """Request para cancelar orden"""
    reason: Optional[str] = None
