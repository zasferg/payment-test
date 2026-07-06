from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, status

from api.core.dependencies import APIKeyDependency, SessionDependency
from api.infrastructure.repositories.payment import PaymentRepository
from api.infrastructure.schemas.payment import CreatePaymentRequest, CreatePaymentResponse, PaymentRead

router = APIRouter(prefix="/api/v1/payments", tags=["payments"])


@router.post("", status_code=status.HTTP_202_ACCEPTED, response_model=CreatePaymentResponse)
async def create_payment(
    payload: CreatePaymentRequest,
    idempotency_key: Annotated[str, Header(..., alias="Idempotency-Key")],
    _: APIKeyDependency,
    session: SessionDependency,
) -> CreatePaymentResponse:
    repository = PaymentRepository(session)
    return await repository.create_payment(payload, idempotency_key)


@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(
    payment_id: UUID,
    _: APIKeyDependency,
    session: SessionDependency,
) -> PaymentRead:
    repository = PaymentRepository(session)
    payment = await repository.get_payment(payment_id)
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment
