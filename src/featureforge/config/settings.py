"""
Centralized configuration management for FeatureForge.

All configuration is loaded from environment variables with sensible defaults.
Uses pydantic-settings for validation, type coercion, and .env file support.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from featureforge.observability.logging import LogConfig

class KafkaSettings(BaseSettings):
    """Kafka broker configuration."""

    model_config = SettingsConfigDict(env_prefix="KAFKA_")

    bootstrap_servers: str = "localhost:9092"
    schema_registry_url: str = "http://localhost:8081"
    consumer_group_id: str = "featureforge-consumers"
    auto_offset_reset: str = "latest"


class RedisSettings(BaseSettings):
    """Redis online store configuration."""

    model_config = SettingsConfigDict(env_prefix="REDIS_")

    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: str = ""
    key_prefix: str = "ff:"
    ttl_seconds: int = Field(default=86400, description="Feature TTL in seconds")

class SparkSettings(BaseSettings):
    """Spark processing configuration."""

    model_config = SettingsConfigDict(env_prefix="SPARK_")

    app_name: str = "featureforge-streaming"
    master: str = "local[*]"
    log_level: str = "WARN"
    checkpoint_dir: str = "/tmp/featureforge/checkpoints"
    trigger_interval: str = "30 seconds"
    watermark_delay: str = "10 minutes"

class FeatureStoreSettings(BaseSettings):
    """Feature store configuration."""

    model_config = SettingsConfigDict(env_prefix="FEATURE_STORE_")

    online_enabled: bool = True
    offline_enabled: bool = True
    delta_table_path: str = "/tmp/featureforge/delta"


class VectorStoreSettings(BaseSettings):
    """Qdrant vector store configuration."""

    model_config = SettingsConfigDict(env_prefix="VECTOR_")

    host: str = "localhost"
    port: int = 6333
    grpc_port: int = 6334
    use_grpc: bool = False
    api_key: str | None = None
    collection_name: str = "featureforge_embeddings"
    vector_dim: int = 1536
    distance_metric: str = "Cosine"
    top_k_default: int = 10

class Settings(BaseSettings):
    """
    Root application settings.
    
    Loads configuration from environment variables and .env files.
    Each subsystem has its own prefix (KAFKA_, REDIS_, SPARK_, etc.).
    
    Example:
        >>> settings = Settings()
        >>> print(settings.kafka.bootstrap_servers)
        'localhost:9092'

        # Override via environment:
        # export KAFKA_BOOTSTRAP_SERVERS=broker:29092
        # export REDIS_HOST=redis-primary
        # export LOG_LEVEL=DEBUG
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    environment: str = Field(
        default="development",
        description="Runtime environment: development, staging, production",
    )
    debug: bool = False

    kafka: KafkaSettings = KafkaSettings()
    redis: RedisSettings = RedisSettings()
    spark: SparkSettings = SparkSettings()
    feature_store: FeatureStoreSettings = FeatureStoreSettings()
    logging: LogConfig = LogConfig()
    vector_store: VectorStoreSettings = VectorStoreSettings()

def get_settings() -> Settings:
    """
    Get application settings singleton.

    Returns:
        Validated application settings loaded from environment.

    Example:
        >>> settings = get_settings()
        >>> settings.kafka.bootstrap_servers
        'localhost:9092'
    """
    return Settings()