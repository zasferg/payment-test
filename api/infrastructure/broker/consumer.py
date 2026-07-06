import asyncio
import random
from datetime import datetime, timedelta
from typing import Any, Dict

import httpx
from faststream import FastStream
from faststream.rabbit import RabbitBroker

from api.core.config import settings
from api.infrastructure.broker.rabbit import publish_to_queue
from api.infrastructure.database.models.models import Payment, PaymentStatus
from api.infrastructure.database.session import async_session


broker = RabbitBroker(settings.RABBIT_URL)
app = FastStream(broker)

MAX_RETRIES = 3


@broker.subscriber(settings.RABBITMQ_QUEUE)
async def handle_payment(message: Dict[str, Any]) -> None:
    payment_id = message.get("payment_id")
    attempt = int(message.get("attempt", 1))
    if not payment_id:
        return

    async with async_session() as session:
        payment = await session.get(Payment, payment_id)
        if payment is None:
            return

        if payment.status != PaymentStatus.PAYMENT_PENDING:
            return

        try:
            await asyncio.sleep(random.uniform(2, 5))
            should_succeed = random.random() < 0.9
            payment.status = (
                PaymentStatus.PAYMENT_SUCCEEDED if should_succeed else PaymentStatus.PAYMENT_FAILED
            )
            payment.processed_at = datetime.utcnow()
            await session.commit()

            if payment.status == PaymentStatus.PAYMENT_FAILED:
                raise RuntimeError("simulated payment processing failure")

            await send_webhook_notification(payment)
        except Exception as exc:
            payment.status = PaymentStatus.PAYMENT_FAILED
            payment.processed_at = datetime.utcnow()
            await session.commit()

            if attempt >= MAX_RETRIES:
                await publish_to_queue(
                    settings.RABBITMQ_DLQ,
                    {
                        "payment_id": str(payment.id),
                        "attempt": attempt,
                        "error": str(exc),
                        "status": payment.status.value,
                    },
                )
                return

            retry_delay = 2**attempt
            await asyncio.sleep(retry_delay)
            await publish_to_queue(
                settings.RABBITMQ_QUEUE,
                {
                    **message,
                    "attempt": attempt + 1,
                    "retry_at": (datetime.utcnow() + timedelta(seconds=retry_delay)).isoformat(),
                },
            )


async def send_webhook_notification(payment: Payment) -> None:
    payload = {
        "payment_id": str(payment.id),
        "status": payment.status.value,
        "amount": str(payment.amount),
        "currency": payment.currency,
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(payment.webhook_url, json=payload)
                response.raise_for_status()
            return
        except Exception as exc:
            if attempt >= MAX_RETRIES:
                raise RuntimeError(f"webhook delivery failed: {exc}") from exc
            await asyncio.sleep(2**attempt)


if __name__ == "__main__":
    import asyncio

    async def main() -> None:
        while True:
            try:
                await app.run()
                break
            except Exception as exc:
                print(f"Consumer startup failed: {exc}. Retrying in 5 seconds...")
                await asyncio.sleep(5)

    asyncio.run(main())
