import json
from typing import Any, Dict

import aio_pika
from aio_pika.exceptions import ChannelPreconditionFailed

from api.core.config import settings


async def publish_to_queue(queue_name: str, payload: Dict[str, Any]) -> None:
    connection = await aio_pika.connect_robust(settings.RABBIT_URL)
    try:
        channel = await connection.channel()
        queue_args = {}
        if queue_name == settings.RABBITMQ_QUEUE:
            queue_args = {
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.RABBITMQ_DLQ,
            }

        try:
            await channel.declare_queue(queue_name, durable=True, arguments=queue_args)
        except ChannelPreconditionFailed:
            # Queue already exists with different declaration arguments.
            # The queue can still be used for publishing, so continue.
            if channel.is_closed:
                channel = await connection.channel()

        if queue_name == settings.RABBITMQ_DLQ:
            try:
                await channel.declare_queue(settings.RABBITMQ_DLQ, durable=True)
            except ChannelPreconditionFailed:
                if channel.is_closed:
                    channel = await connection.channel()

        await channel.default_exchange.publish(
            aio_pika.Message(body=json.dumps(payload).encode()),
            routing_key=queue_name,
        )
    finally:
        await connection.close()
