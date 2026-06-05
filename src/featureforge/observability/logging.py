"""  
Structured logging configuration 

Provides consistent, JSON-formatted logging across all components.
Supports both development (human-readable) and production (JSON) formats.
"""

import logging
import sys
from typing import Any

import structlog
from pydantic import BaseModel

class LogConfig(BaseModel):
    """Logging configuration settings."""

    level: str = "INFO"
    format: str = 'json' # "json" for production, "console" for development
    service_name: str = "featureforge"

def configure_logging(config: LogConfig | None = None) -> None:
    """  
    Configure structured logging for application.

    Args:
        config: Logging configuration. Uses defaults if not provided.

    Example:
        >>> configure_logging(LogConfig(level="DEBUG", format="console"))
    """

    if config is None:
        config = LogConfig()

    # Determine log level
    log_level = getattr(logging, config.level.upper(), logging.INFO)

    # Shared processors for all the log entries
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if config.format == "console":
        # Human-readable output for development
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True),
        ]
    else:
        # JSON output for production (ELK, Cloudwatch, etc.)
        processors = shared_processors + [
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ]

    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Also configure standard library logging (for third-party libraries)
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=log_level,
    )

def get_logger(name: str) -> structlog.stdlib.BoundLogger:
     """
    Get a configured logger instance.

    Args:
        name: Logger name, typically __name__ of the calling module.

    Returns: Configured structlog logger.

    Example:
        >>> logger = get_logger(__name__)
        logger.info("Processing started", user_id="123", batchsize=100)
    """
    return structlog.get_logger(name)