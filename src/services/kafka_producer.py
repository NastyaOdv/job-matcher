import json
from typing import Any, Optional

from kafka import KafkaProducer

from src.logger.logger_config import logger


class KafkaProducerManager:
    def __init__(self, bootstrap_servers: str = "localhost:9092", producer_kwargs: dict[str, Any] | None = None) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._producer_kwargs = producer_kwargs or {}
        self._producer: Optional[KafkaProducer] = None

    def _get_producer(self) -> KafkaProducer:
        if self._producer is None:
            logger.debug(f"Connecting Kafka producer to {self._bootstrap_servers}")
            try:
                self._producer = KafkaProducer(
                    bootstrap_servers=self._bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                    **self._producer_kwargs,
                )
                logger.info("✅ Kafka producer created successfully")
            except Exception as e:
                logger.exception(f"❌ Failed to create Kafka producer: {e}")
                raise
        return self._producer

    def send_job(self, topic: str, job: dict) -> None:
        producer = self._get_producer()
        logger.debug("Kafka producer.send topic=%s value=%s", topic, job)
        future = producer.send(topic, value=job)
        record_metadata = future.get(timeout=10)
        logger.info(
            "Kafka message sent topic=%s partition=%s offset=%s",
            record_metadata.topic,
            record_metadata.partition,
            record_metadata.offset,
        )

    def close(self) -> None:
        if self._producer is None:
            return
        logger.info("🔻 Closing Kafka producer")
        self._producer.flush()
        self._producer.close()
        self._producer = None
        logger.info("✅ Kafka producer closed")


kafka_producer = KafkaProducerManager()
