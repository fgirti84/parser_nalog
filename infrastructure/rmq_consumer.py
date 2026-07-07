import json
import logging
from typing import Callable, Awaitable

import aio_pika

from infrastructure.config import settings

logger = logging.getLogger(__name__)


class RMQSearchConsumer:
    def __init__(self, handler: Callable[[str], Awaitable[None]]):
        self.handler = handler
        self.connection: aio_pika.RobustConnection | None = None

    async def start(self):
        self.connection = await aio_pika.connect_robust(settings.rmq_url)
        channel = await self.connection.channel()
        await channel.set_qos(prefetch_count=1)
        queue = await channel.declare_queue(settings.rmq_search_queue, durable=True)

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    try:
                        body = json.loads(message.body.decode())
                        search_string = body.get("search_string", "")
                        await self.handler(search_string)
                    except Exception as e:
                        logger.error("RMQ consumer error: %s", e)

    async def close(self):
        if self.connection:
            await self.connection.close()
