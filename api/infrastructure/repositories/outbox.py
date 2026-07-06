import asyncio
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.config import settings
from api.core.utils import utc_now
from api.infrastructure.broker.rabbit import publish_to_queue
from api.infrastructure.database.models.models import OutboxEvent, OutboxStatus
from api.infrastructure.database.session import async_session
from api.infrastructure.repositories.base import BaseRepository


class OutboxRepository(BaseRepository[OutboxEvent]):
    model = OutboxEvent

    async def list_pending(self):
        stmt = (
            select(self.model)
            .where(self.model.status == OutboxStatus.OUTBOX_PENDING)
            .where(self.model.next_attempt_at <= utc_now())
            .order_by(self.model.created_at.asc())
            .limit(10)
        )
        return (await self.session.scalars(stmt)).all()


async def publish_outbox_events() -> None:
    while True:
        try:
            async with async_session() as session:
                repository = OutboxRepository(session)
                events = await repository.list_pending()

                for event in events:
                    try:
                        await publish_to_queue(settings.RABBITMQ_QUEUE, event.payload)
                        event.status = OutboxStatus.OUTBOX_PUBLISHED
                        event.retries += 1
                        event.updated_at = utc_now()
                    except Exception:
                        event.retries += 1
                        if event.retries >= 3:
                            event.status = OutboxStatus.OUTBOX_FAILED
                            event.next_attempt_at = utc_now() + timedelta(minutes=5)
                        else:
                            event.next_attempt_at = utc_now() + timedelta(seconds=2**event.retries)
                        event.updated_at = utc_now()

                await session.commit()
        except Exception:
            pass
        await asyncio.sleep(2)


async def start_outbox_publisher() -> None:
    await publish_outbox_events()
