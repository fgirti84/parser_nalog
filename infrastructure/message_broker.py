import json
import logging
from typing import Optional

import aio_pika
from aiokafka import AIOKafkaProducer

from domain.models import SearchResponse, SearchRequest
from domain.ports import MessageBroker
from infrastructure.config import settings

logger = logging.getLogger(__name__)


class RabbitKafkaMessageBroker(MessageBroker):
    def __init__(self):
        self.rmq_connection: Optional[aio_pika.RobustConnection] = None
        self.rmq_channel: Optional[aio_pika.Channel] = None
        self.kafka_producer: Optional[AIOKafkaProducer] = None

    async def connect(self):
        self.rmq_connection = await aio_pika.connect_robust(settings.rmq_url)
        self.rmq_channel = await self.rmq_connection.channel()
        await self.rmq_channel.declare_queue(settings.rmq_status_queue, durable=True)

        self.kafka_producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap,
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False, default=str).encode(),
        )
        await self.kafka_producer.start()

    async def publish_status(self, response: SearchResponse, request: SearchRequest):
        if not self.rmq_channel:
            return
        msg = {
            "request": {"search_string": request.search_string},
            "response": {
                "success": response.success,
                "error": response.error,
                "duration": response.duration,
                "collect_time": response.collect_time,
                "total": response.total,
            },
        }
        await self.rmq_channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(msg, ensure_ascii=False).encode(),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            ),
            routing_key=settings.rmq_status_queue,
        )
        logger.info("Status sent to RMQ: %s", request.search_string)

    async def publish_entity(self, entity: dict, response: SearchResponse, request: SearchRequest):
        if not self.kafka_producer:
            return
        msg = {
            "request": {"search_string": request.search_string},
            "response": response,
        }
        await self.kafka_producer.send_and_wait(settings.kafka_topic, msg)
    

    async def close(self):
        if self.kafka_producer:
            await self.kafka_producer.stop()
        if self.rmq_connection:
            await self.rmq_connection.close()