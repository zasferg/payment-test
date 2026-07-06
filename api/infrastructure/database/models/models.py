from datetime import datetime, UTC
from decimal import Decimal
from typing import Any, Dict, Optional
from uuid import UUID as StdUUID, uuid4

from sqlalchemy import DateTime, JSON, Numeric, String, UUID as SAUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from api.core.enums import OutboxStatus, PaymentStatus
from api.core.utils import utc_now


class Base(DeclarativeBase):
    pass


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[StdUUID] = mapped_column(
        SAUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    idempotency_key: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False,
        index=True,
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        String,
        nullable=True,
    )
    payload_data: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )
    status: Mapped[PaymentStatus] = mapped_column(
        String,
        default=PaymentStatus.PAYMENT_PENDING.value,
        nullable=False,
    )
    webhook_url: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False,
    )
    processed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
    )


class OutboxEvent(Base):
    __tablename__ = "outbox"

    id: Mapped[StdUUID] = mapped_column(
        SAUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    payment_id: Mapped[StdUUID] = mapped_column(
        SAUUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    payload: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[OutboxStatus] = mapped_column(
        String,
        default=OutboxStatus.OUTBOX_PENDING.value,
        nullable=False,
    )
    retries: Mapped[int] = mapped_column(default=0, nullable=False)
    next_attempt_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

