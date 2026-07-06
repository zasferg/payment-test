from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from api.infrastructure.database.models.models import OutboxEvent, OutboxStatus, Payment, PaymentStatus
from api.infrastructure.repositories.base import BaseRepository
from api.infrastructure.schemas.payment import CreatePaymentRequest, CreatePaymentResponse, PaymentRead


class PaymentRepository(BaseRepository[Payment]):
    model = Payment

    def __init__(self, session: AsyncSession):
        super().__init__(session)

    async def create_payment(self, payload: CreatePaymentRequest, idempotency_key: str) -> CreatePaymentResponse:
        existing = await self.get_one(idempotency_key=idempotency_key)
        if existing is not None:
            return CreatePaymentResponse(
                payment_id=existing.id,
                status=existing.status if isinstance(existing.status, str) else existing.status.value,
                created_at=existing.created_at,
            )

        payment = Payment(
            idempotency_key=idempotency_key,
            amount=payload.amount,
            currency=payload.currency.upper(),
            description=payload.description,
            payload_data=payload.metadata,
            webhook_url=str(payload.webhook_url),
            status=PaymentStatus.PAYMENT_PENDING,
        )
        await self.add(payment)

        outbox_event = OutboxEvent(
            payment_id=payment.id,
            event_type="payment.created",
            payload={
                "payment_id": str(payment.id),
                "amount": str(payment.amount),
                "currency": payment.currency,
                "idempotency_key": payment.idempotency_key,
            },
            status=OutboxStatus.OUTBOX_PENDING,
        )
        await self.add(outbox_event)
        await self.commit()
        await self.session.refresh(payment)

        return CreatePaymentResponse(
            payment_id=payment.id,
            status=payment.status if isinstance(payment.status, str) else payment.status.value,
            created_at=payment.created_at,
        )

    async def get_payment(self, payment_id: UUID) -> Optional[PaymentRead]:
        payment = await self.get_by_id(payment_id)
        if payment is None:
            return None
        return PaymentRead(
            payment_id=payment.id,
            idempotency_key=payment.idempotency_key,
            amount=payment.amount,
            currency=payment.currency,
            description=payment.description,
            metadata=payment.payload_data,
            status=payment.status if isinstance(payment.status, str) else payment.status.value,
            webhook_url=payment.webhook_url,
            created_at=payment.created_at,
            processed_at=payment.processed_at,
        )
