"""
Generic Kafka producer for FeatureForge

Wraps confluent-kafka with structured logging, metrics, and schema registry support.
All event types flow through this single producer.
"""

import json
from typing import Any, Callable

from confluent_kafka import Producer, KafkaException
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.json_schema import JSONSerializer
from confluent_kafka.serialization import SerializationContext, MessageField

from featureforge.config.settings import KafkaSettings
from featureforge.models.events import BaseEvent
from featureforge.observability.logging import get_logger

logger = get_logger(__name__)

class FeatureForgeProducer:
    """
    Thread-safe Kafka producer with schema registry integration.

    Handles serialization, delivery confirmation, and structured logging for all event types in the platform.

    Example:
        >>> settings = KafkaSettings()
        >>> producer = FeatureForgeProducer(settings)
        >>> producer.produce("user-events", event)
        >>> producer.flush()
    """

    def __init__(self, settings: KafkaSettings) -> None:
        self._settings = settings
        self._producer = Producer(self._build_config())
        self._schema_registry = SchemaRegistryClient(
            {"url": settings.schema_registry_url}
        )
        logger.info(
            "kafka_producer_initialized",
            bootstrap_servers=settings.bootstrap_servers,
            schema_registry=settings.schema_registry_url,
        )

    def _build_config(self) -> dict[str, Any]:
        return {
            "bootstrap.servers": self._settings.bootstrap_servers,
            "acks":"all",                   # wait for all in-sync replicas
            "enable.idempotence": True,     # exactly-once delivery semantics
            "compression.type": "snappy",
            "linger.ms": 5,                 # small batching window
            "retries": 5,
            "retry.backoff.ms": 300, 
        }
    
    def _delivery_callback(
            self, err: KafkaException | None, msg: Any
    ) -> None:
        if err:
            logger.error(
                "kafka_delivery_failed",
                topic=msg.topic(),
                partition=msg.partition(),
                error=str(err),
            )
        else:
            logger.debug(
                "kafka_delivery_confirmed",
                topic=msg.topic(),
                partition=msg.partition(),
                offset=msg.offset(),
            )

        
    def produce(
            self,
            topic: str,
            event: BaseEvent,
            key: str |None = None,
            on_delivery: Callable | None = None,
    ) -> None:
        """
            Serialize and publish a single event to a Kafka topic.

            Args:
                topic: Target Kafka topic name.
                event: Any event that inherits from BaseEvent.
                key: Optional partition key. Defaults to event.user_id.
                on_delivery: Optional delivery callback override.

            Raises:
                KafkaException: If the message cannot be enqueues.
        """

        partition_key = (key or event.user_id).encode("utf-8")
        payload = event.model_dump_json().encode("utf-8")
        callback = on_delivery or self._delivery_callback


        try:
            self._producer.produce(
                topic=topic,
                key=partition_key,
                value=payload,
                on_delivery=callback,
            )
            self._producer.poll(0) # trigger delivery callback without blocking
        except KafkaException as e:
            logger.error(
                "kafka_producer_failed",
                topic=topic,
                event_type=event.event_type,
                event_id=str(event.event_id),
                error=str(e),
            )
            raise

    def flush(self, timeout: float = 10.0) -> int:
        """
        Wait for all enqueued messages to be delivered.

        Args:
            timeout: Max seconds to wait.

        Returns:
            Number of messages still in the queue (0 means fully flushed).
        """

        remaining = self._producer.flush(timeout)
        if remaining > 0:
            logger.warning("kafka_flush_incomplete", remaining_messages=remaining)
        return remaining
    
    def __enter__(self) -> "FeatureForgeProducer":
        return self
    
    def __exit__(self, *_: Any) -> None:
        self.flush()