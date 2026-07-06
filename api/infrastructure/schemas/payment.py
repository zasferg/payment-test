from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


class CreatePaymentRequest(BaseModel):
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(..., min_length=3, max_length=3)
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    webhook_url: HttpUrl


class CreatePaymentResponse(BaseModel):
    payment_id: UUID
    status: str
    created_at: datetime


class PaymentRead(BaseModel):
    payment_id: UUID
    idempotency_key: str
    amount: Decimal
    currency: str
    description: Optional[str]
    metadata: Dict[str, Any]
    status: str
    webhook_url: str
    created_at: datetime
    processed_at: Optional[datetime] = None
