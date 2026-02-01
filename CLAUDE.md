# FeatureForge - Real-Time Feature Platform

## Project Overview
FeatureForge is a production-grade real-time feature platform for ML systems. It bridges data engineering and ML production by providing streaming feature computation, online/offline storage, and low-latency serving.

**Primary Goal**: Build a portfolio project demonstrating mastery of streaming data pipelines, feature stores, and ML infrastructure.

## CRITICAL: Production-Grade Standards

**This project must be built to industry standards from day one.** Every component must be:

- **Deploy-ready**: No "fix it later" patterns. Code is production-ready when written.
- **Reusable**: Others will clone and use this repo. Clean, documented, configurable code.
- **Observable**: Structured logging (structlog), metrics (Prometheus), health checks from the start.
- **Testable**: Every component has corresponding unit and integration tests.
- **Configurable**: Zero hardcoded values. All config via environment variables with sensible defaults.
- **Type-safe**: Full type hints on all functions. Validated with mypy in strict mode.
- **Secure**: No secrets in code. Proper error handling. Input validation via Pydantic.
- **Documented**: Google-style docstrings. Clear README for each major component.

**The bar**: If code isn't good enough to demo in a FAANG interview or deploy to production, it doesn't get written.

## Tech Stack
- **Streaming**: Apache Kafka, Confluent Schema Registry
- **Compute**: PySpark (Structured Streaming + Batch), dbt
- **Storage**: Redis (online), Delta Lake on S3 (offline)
- **Serving**: FastAPI, gRPC
- **Orchestration**: Apache Airflow
- **Observability**: Prometheus, Grafana, Great Expectations
- **Infrastructure**: Docker, Kubernetes, Terraform
- **Language**: Python 3.11+

## Project Structure
```
featureforge/
├── src/featureforge/           # Main Python package
│   ├── __init__.py             # Package init with version
│   ├── config/                 # Configuration management
│   │   ├── __init__.py
│   │   └── settings.py         # Pydantic settings (env-based config)
│   ├── models/                 # Pydantic data models
│   │   ├── __init__.py
│   │   └── events.py           # Event schemas
│   ├── ingestion/              # Kafka producers, consumers
│   │   ├── __init__.py
│   │   ├── producer.py         # Generic Kafka producer
│   │   └── event_generator.py  # E-commerce event simulation
│   ├── compute/                # Spark streaming & batch jobs
│   │   ├── __init__.py
│   │   └── stream_processor.py # Main streaming job
│   ├── feature_store/          # Online/offline stores
│   │   ├── __init__.py
│   │   ├── online/             # Redis-backed online store
│   │   └── offline/            # Delta Lake offline store
│   ├── serving/                # FastAPI endpoints
│   │   ├── __init__.py
│   │   └── api.py              # Feature serving API
│   └── observability/          # Monitoring, metrics
│       ├── __init__.py
│       └── logging.py          # Structured logging setup
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── conftest.py             # Pytest fixtures
│   ├── unit/                   # Unit tests
│   └── integration/            # Integration tests
├── scripts/                    # CLI entry points
│   └── run_generator.py        # Event generator CLI
├── infra/                      # Infrastructure as code
│   └── docker-compose.yml      # Local dev environment
├── pyproject.toml              # Project config (deps, tools)
├── Makefile                    # Developer commands
└── docs/                       # Documentation
```

## Commands
```bash
# Development
make dev-up              # Start local Docker environment
make dev-down            # Stop local environment
make test                # Run all tests
make test-unit           # Run unit tests only
make lint                # Run ruff + mypy

# Spark Jobs
make spark-streaming     # Start streaming job
make spark-batch         # Run batch job

# Infrastructure
make infra-plan          # Terraform plan
make infra-apply         # Terraform apply
```

## Code Style
- Use type hints on all functions
- Docstrings: Google style
- Imports: isort with black-compatible settings
- Max line length: 88 (black default)
- Use Pydantic for data validation
- Prefer composition over inheritance

## Architecture Constraints
- Online serving latency: <10ms p99
- Feature freshness: <1 minute for streaming features
- All features must have schema definitions in registry
- Point-in-time correctness required for training data
- No data leakage between training and serving

## Key Files
- `src/featureforge/config/settings.py` - Environment-based configuration
- `src/featureforge/models/events.py` - Pydantic event schemas
- `src/featureforge/compute/stream_processor.py` - Spark streaming job
- `src/featureforge/feature_store/online/redis_store.py` - Online feature serving
- `src/featureforge/feature_store/offline/delta_store.py` - Offline feature storage
- `src/featureforge/serving/api.py` - FastAPI serving layer
- `src/featureforge/observability/logging.py` - Structured logging setup
- `infra/docker-compose.yml` - Local development environment

## Testing Requirements
- Unit tests for all feature transformations
- Integration tests for Kafka → Spark → Redis flow
- Load tests for serving latency validation
- Data quality tests with Great Expectations

## DO NOT
- Modify `infra/terraform/` without explicit approval
- Skip schema registry for any Kafka topics
- Use `print()` - use structured logging
- Commit secrets or credentials
