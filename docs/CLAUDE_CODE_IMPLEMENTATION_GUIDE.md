# FeatureForge: Claude Code Implementation Guide

## How to Use This Guide

This document provides phase-by-phase instructions for building FeatureForge with Claude Code. Each phase includes:
- **Goal**: What you're building
- **Prompts**: Exact prompts to give Claude Code
- **Verification**: How to know it's working
- **Common Issues**: What might go wrong

---

## Pre-Setup: Configuring Claude Code

### Step 1: Create Project Directory
```bash
mkdir -p ~/projects/featureforge
cd ~/projects/featureforge
git init
```

### Step 2: Initialize Claude Code Memory
```bash
# Start Claude Code
claude

# Run init to generate base CLAUDE.md
/init
```

### Step 3: Replace CLAUDE.md with Project-Specific Version
Copy the provided `CLAUDE.md` file to your project root. This tells Claude Code:
- Project structure and tech stack
- Code style requirements
- Commands to use
- Architecture constraints

### Step 4: Configure Permissions (Optional)
Create `.claude/settings.json` for safe auto-approval:
```json
{
  "allow": [
    "Bash(cat:*)",
    "Bash(ls:*)",
    "Bash(tree:*)",
    "Bash(rg:*)",
    "Bash(grep:*)",
    "Bash(make:*)",
    "Bash(docker:*)",
    "Bash(pytest:*)",
    "Bash(python:*)"
  ]
}
```

---

## Phase 1: Development Environment (Week 1)

### Goal
Set up local development with Docker Compose: Kafka, Redis, Spark, and all dependencies running locally.

### Prompt 1.1: Project Scaffolding
```
Create the project structure for FeatureForge, a real-time feature platform.

Structure needed:
- src/ingestion/ - Kafka producers and connectors
- src/compute/ - Spark streaming and batch jobs
- src/feature_store/ - Online (Redis) and offline (Delta Lake) stores
- src/serving/ - FastAPI serving layer
- src/observability/ - Monitoring and drift detection
- infra/ - Docker, Terraform, Helm
- tests/ - Unit, integration, e2e
- examples/ - Demo scenarios

Create:
1. pyproject.toml with dependencies (pyspark, kafka-python, redis, fastapi, delta-spark, great-expectations, pydantic)
2. Makefile with common commands
3. .gitignore for Python/Spark projects
4. README.md with project overview
```

### Prompt 1.2: Docker Compose Environment
```
Create a docker-compose.yml for local development with:

1. Kafka (Confluent) with:
   - Single broker (kafka:9092, localhost:29092)
   - Zookeeper
   - Schema Registry (localhost:8081)
   - Kafka UI (localhost:8080)

2. Redis:
   - Single instance (localhost:6379)
   - Persistence enabled

3. MinIO (S3-compatible):
   - API on localhost:9000
   - Console on localhost:9001
   - Pre-create bucket "featureforge"

4. Spark (optional for local, we'll use local[*] mode)

Include health checks and proper networking.
```

### Prompt 1.3: Verify Setup
```
Create a script at scripts/verify_setup.py that:
1. Connects to Kafka and creates a test topic
2. Produces and consumes a test message
3. Connects to Redis and sets/gets a test key
4. Connects to MinIO and uploads/downloads a test file
5. Prints success/failure for each check

Make it runnable with: python scripts/verify_setup.py
```

### Verification
```bash
make dev-up
python scripts/verify_setup.py
# All checks should pass
```

---

## Phase 2: Streaming Ingestion (Weeks 2-3)

### Goal
Kafka topics with Avro schemas, producers generating synthetic data, Schema Registry integration.

### Prompt 2.1: Schema Definitions
```
Create Avro schemas for our feature platform in src/ingestion/schemas/:

1. user_event.avsc - User behavior events:
   - event_id (string)
   - user_id (string)
   - event_type (enum: page_view, click, purchase, add_to_cart)
   - product_id (string, nullable)
   - amount (double, nullable)
   - timestamp (long, milliseconds)
   - properties (map<string, string>)

2. transaction.avsc - Financial transactions:
   - transaction_id (string)
   - user_id (string)
   - merchant_id (string)
   - amount (double)
   - currency (string)
   - status (enum: pending, completed, failed, refunded)
   - timestamp (long)
   - location (record: lat, lon)

3. user_profile.avsc - User profile updates (CDC):
   - user_id (string)
   - email (string)
   - created_at (long)
   - updated_at (long)
   - tier (enum: free, premium, enterprise)
   - preferences (map<string, string>)

Register these with Schema Registry on startup.
```

### Prompt 2.2: Synthetic Data Generator
```
Create src/ingestion/generators/synthetic_data.py that:

1. Generates realistic user behavior events:
   - 1000 simulated users
   - Realistic patterns (more purchases during business hours, etc.)
   - Configurable throughput (events/second)

2. Generates transactions:
   - Linked to user events (purchases trigger transactions)
   - Realistic amounts ($10-$500 range, occasional high-value)
   - Some fraudulent patterns (rapid transactions, location jumps)

3. Uses Faker for realistic data but deterministic seed for reproducibility

Create a CLI: python -m src.ingestion.generators.synthetic_data --rate 100 --duration 60
```

### Prompt 2.3: Kafka Producer
```
Create src/ingestion/producers/event_producer.py:

1. Confluent Kafka producer with Avro serialization
2. Schema Registry integration
3. Exactly-once semantics (idempotent producer)
4. Proper error handling and retry logic
5. Metrics: messages_produced, produce_latency, errors

The producer should:
- Accept events from the generator
- Serialize with Avro
- Produce to appropriate topics (user_events, transactions)
- Handle backpressure gracefully

Include unit tests in tests/unit/test_event_producer.py
```

### Verification
```bash
# Start environment
make dev-up

# Run producer for 30 seconds
python -m src.ingestion.generators.synthetic_data --rate 100 --duration 30

# Check Kafka UI at localhost:8080
# Should see messages in user_events and transactions topics

# Verify schemas in Schema Registry
curl localhost:8081/subjects
```

---

## Phase 3: Streaming Feature Computation (Weeks 4-6)

### Goal
Spark Structured Streaming job computing real-time features from Kafka.

### Prompt 3.1: Spark Session Configuration
```
Create src/compute/spark_config.py with:

1. SparkSession builder for both local and cluster modes
2. Delta Lake configuration
3. Kafka source configuration
4. Checkpointing configuration
5. Watermark and late data handling settings

Configuration should support:
- Local mode: local[*] with in-memory state
- Cluster mode: Kubernetes/YARN with S3 state

Include environment-based configuration (dev, staging, prod).
```

### Prompt 3.2: Feature Definitions
```
Create src/compute/features/definitions.py with Pydantic models:

1. FeatureDefinition class:
   - name: str
   - description: str
   - dtype: Literal["int64", "float64", "string", "array", "map"]
   - entity: str (e.g., "user", "merchant")
   - freshness: timedelta
   - computation: Literal["streaming", "batch"]
   - window: Optional[timedelta]
   - aggregation: Optional[str]

2. Define these features:
   - user_events_last_hour (count, 1h window)
   - user_events_last_24h (count, 24h window)
   - user_spend_last_hour (sum of amount, 1h window)
   - user_avg_transaction_amount (avg, 24h window)
   - user_unique_merchants_24h (approx_count_distinct)
   - merchant_transaction_count_1h (count per merchant)

Include validation that window features have windows defined.
```

### Prompt 3.3: Streaming Feature Pipeline
```
Create src/compute/streaming/feature_pipeline.py:

A Spark Structured Streaming job that:

1. Reads from Kafka topics (user_events, transactions)
2. Deserializes Avro using Schema Registry
3. Computes windowed aggregations:
   - Tumbling windows for hourly features
   - Sliding windows for rolling features
   - Watermarks for late data (10 minutes)

4. Outputs to:
   - Redis (online store) via foreachBatch
   - Delta Lake (offline store) as streaming sink

5. Handles:
   - Schema evolution
   - Checkpoint recovery
   - Graceful shutdown

The pipeline should be composable - easy to add new features.

Include integration test that:
- Starts pipeline
- Produces test events
- Verifies features appear in Redis within 2 minutes
```

### Prompt 3.4: Redis Sink
```
Create src/compute/streaming/sinks/redis_sink.py:

A foreachBatch writer that:
1. Batches feature updates efficiently
2. Uses Redis pipeline for bulk writes
3. Sets TTL based on feature freshness
4. Handles connection failures with retry
5. Tracks metrics: writes_per_second, latency, errors

Key structure: feature:{entity_type}:{entity_id}
Value: JSON with feature values and timestamp

Example:
  Key: feature:user:user_123
  Value: {"events_last_hour": 45, "spend_last_hour": 234.50, "updated_at": "2026-01-29T10:30:00Z"}
```

### Verification
```bash
# Start all services
make dev-up

# Start streaming pipeline (in separate terminal)
make spark-streaming

# Generate events (in separate terminal)
python -m src.ingestion.generators.synthetic_data --rate 100 --duration 120

# Check Redis for features
redis-cli
> KEYS feature:user:*
> GET feature:user:user_001

# Check Delta Lake (via MinIO console or spark-shell)
```

---

## Phase 4: Offline Store & Training Data (Weeks 7-9)

### Goal
Delta Lake storage, point-in-time correct training data generation.

### Prompt 4.1: Delta Lake Store
```
Create src/feature_store/offline/delta_store.py:

1. DeltaFeatureStore class with methods:
   - write_features(df, feature_group, mode="append")
   - read_features(feature_group, start_time, end_time)
   - get_latest_features(feature_group, entity_ids)
   - time_travel(feature_group, as_of_timestamp)

2. Partitioning strategy:
   - Partition by date (year/month/day)
   - Z-order by entity_id for fast lookups

3. Table structure:
   - s3://featureforge/features/{feature_group}/
   - Columns: entity_id, feature_values (struct), event_time, processing_time

4. Maintenance operations:
   - OPTIMIZE for compaction
   - VACUUM for cleanup
   - Schema evolution support
```

### Prompt 4.2: Point-in-Time Joins
```
Create src/feature_store/training/point_in_time_join.py:

The most critical component - ensures no data leakage in training data.

Function: generate_training_data(
    labels_df,  # DataFrame with entity_id, label, label_timestamp
    feature_groups: List[str],
    output_path: str
) -> str

Logic:
1. For each row in labels_df:
   - Find features where event_time <= label_timestamp
   - Get the LATEST such feature row (max event_time before label)
2. Join all feature groups
3. Handle missing features (null or default)
4. Validate no future data leakage

Include extensive tests:
- Test that features from after label_timestamp are NOT included
- Test handling of multiple feature timestamps
- Test entity with no historical features
- Test boundary conditions (exact timestamp match)
```

### Prompt 4.3: dbt Transformations (Batch Features)
```
Create dbt project in src/compute/batch/dbt/:

1. dbt_project.yml configured for Delta Lake (via dbt-spark)

2. Models:
   - staging/stg_transactions.sql - Clean raw transactions
   - staging/stg_user_events.sql - Clean raw events
   - features/user_lifetime_features.sql - Lifetime aggregations
   - features/user_monthly_features.sql - Monthly aggregations
   - features/merchant_features.sql - Merchant-level features

3. Each feature model should:
   - Have schema tests (not_null, unique where applicable)
   - Have data quality tests
   - Be incremental where possible
   - Include documentation

4. Include macros for common patterns (safe_divide, null handling)
```

### Verification
```bash
# Run batch features
cd src/compute/batch/dbt
dbt run
dbt test

# Generate training data
python -c "
from src.feature_store.training.point_in_time_join import generate_training_data
# Create sample labels
# Generate training data
# Verify no leakage
"
```

---

## Phase 5: Serving Layer (Weeks 10-12)

### Goal
FastAPI serving features at <10ms latency.

### Prompt 5.1: Feature API
```
Create src/serving/api/main.py:

FastAPI application with:

1. Endpoints:
   GET /health - Health check
   GET /features/{entity_type}/{entity_id} - Get features for entity
   POST /features/batch - Get features for multiple entities
   GET /features/{entity_type}/{entity_id}/history - Get feature history

2. Response model:
   {
     "entity_id": "user_123",
     "features": {
       "events_last_hour": 45,
       "spend_last_hour": 234.50
     },
     "feature_timestamp": "2026-01-29T10:30:00Z",
     "latency_ms": 8
   }

3. Query parameters:
   - features: Optional list of specific features to return
   - default_on_missing: bool, return defaults vs 404

4. Redis integration with connection pooling
5. Request validation with Pydantic
6. Prometheus metrics middleware
7. OpenAPI documentation

Target: <10ms p99 latency for single entity lookups
```

### Prompt 5.2: Load Testing
```
Create tests/load/test_serving_latency.py:

Using locust or similar:

1. Simulate realistic load:
   - 1000 requests/second
   - Mix of single and batch requests
   - Realistic entity_id distribution (some hot, some cold)

2. Measure and assert:
   - p50 latency < 5ms
   - p99 latency < 10ms
   - Error rate < 0.1%
   - Throughput matches target

3. Generate report with latency histogram

Create Makefile target: make load-test
```

### Prompt 5.3: Training Data Export API
```
Create src/serving/api/training.py:

Endpoints for ML training workflows:

POST /training/generate
  Request: {
    "label_source": "s3://bucket/labels.parquet",
    "feature_groups": ["user_features", "merchant_features"],
    "start_date": "2025-01-01",
    "end_date": "2025-12-31",
    "output_path": "s3://bucket/training_data/"
  }
  Response: {
    "job_id": "job_123",
    "status": "submitted"
  }

GET /training/{job_id}/status
  Response: {
    "job_id": "job_123",
    "status": "completed",
    "output_path": "s3://...",
    "rows_generated": 1000000,
    "duration_seconds": 120
  }

This triggers the point-in-time join as an async Spark job.
```

---

## Phase 6: Observability (Weeks 13-15)

### Goal
Monitoring, drift detection, data quality checks.

### Prompt 6.1: Prometheus Metrics
```
Create src/observability/metrics.py:

Expose metrics for:

1. Ingestion:
   - kafka_messages_consumed_total
   - kafka_consumer_lag
   - schema_validation_errors

2. Compute:
   - spark_records_processed_total
   - spark_batch_duration_seconds
   - feature_computation_latency

3. Feature Store:
   - redis_operations_total
   - redis_latency_seconds
   - delta_write_latency_seconds

4. Serving:
   - api_requests_total
   - api_latency_seconds
   - cache_hit_ratio

Create Prometheus scrape configs and Grafana dashboard JSON.
```

### Prompt 6.2: Feature Drift Detection
```
Create src/observability/drift/detector.py:

1. BaselineDriftDetector class:
   - compute_baseline(feature_name, window="7d") -> FeatureStats
   - detect_drift(feature_name, current_window="1d") -> DriftReport
   
2. Drift methods:
   - KL divergence for distributions
   - Population stability index (PSI)
   - Statistical tests (KS test)

3. Alerting thresholds:
   - Warning: drift_score > 0.1
   - Critical: drift_score > 0.25

4. Integration with Prometheus/Alertmanager

5. Weekly drift report generation
```

### Prompt 6.3: Great Expectations Integration
```
Create src/observability/quality/expectations.py:

1. Expectation suites for:
   - Raw events (schema, completeness, ranges)
   - Computed features (distributions, bounds)
   - Training data (no nulls in required fields, label distribution)

2. Checkpoint configuration for:
   - Streaming validation (sample-based)
   - Batch validation (full dataset)

3. Data docs generation

4. Slack/email alerting on failures
```

---

## Phase 7: Demo & Documentation (Weeks 16-20)

### Prompt 7.1: E-Commerce Demo
```
Create examples/ecommerce_recommendations/:

End-to-end demo showing:

1. Synthetic data: e-commerce user behavior
2. Features: user preferences, product popularity, session features
3. Simple recommendation model (collaborative filtering)
4. Serving: real-time feature lookup for scoring
5. Jupyter notebook walkthrough

Include:
- Docker Compose override for demo
- Sample data generation script
- Model training notebook
- Inference script showing feature lookup
```

### Prompt 7.2: Fraud Detection Demo
```
Create examples/fraud_detection/:

End-to-end demo showing:

1. Synthetic transactions with fraud patterns
2. Features: velocity, location, amount patterns
3. Binary classification model
4. Real-time scoring with feature lookup
5. Drift detection showing model degradation

This is the showcase demo - make it impressive with visualizations.
```

### Prompt 7.3: Documentation
```
Create comprehensive documentation in docs/:

1. docs/getting-started.md - Quick start guide
2. docs/architecture.md - System design explanation
3. docs/api-reference.md - Full API documentation
4. docs/deployment.md - Production deployment guide
5. docs/contributing.md - How to contribute

Also create:
- Architecture diagrams (Mermaid)
- Sequence diagrams for key flows
- Decision log (ADRs)
```

---

## Claude Code Tips for This Project

### Session Management
```bash
# Start focused session
claude

# For complex changes, use plan mode
# Press Shift+Tab twice to enter plan mode
# Review plan before execution

# For long builds, check context periodically
/compact Focus on the current phase implementation
```

### Effective Prompts
```
# Bad: Vague
"Add some tests"

# Good: Specific
"Create unit tests for src/compute/streaming/sinks/redis_sink.py covering:
1. Successful batch write
2. Connection failure with retry
3. TTL setting based on feature config
Use pytest with redis mock"
```

### When Stuck
```
# Ask Claude to explain before changing
"Explain how the point-in-time join in src/feature_store/training/point_in_time_join.py handles the case where a feature was updated multiple times before the label timestamp"

# Then ask for changes
"Now modify it to also handle..."
```

### Subagent Usage
For research-heavy tasks:
```
"Research how Databricks Feature Store handles schema evolution, and how we should implement it in our Delta Lake store. Do this research in parallel with investigating how Feast handles the same problem."
```

---

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Kafka not starting | Check Zookeeper logs, ensure ports aren't used |
| Spark job OOM | Increase driver/executor memory in spark_config.py |
| Redis connection refused | Check Docker network, use host.docker.internal |
| Delta Lake schema mismatch | Use mergeSchema=true or migrate explicitly |
| Slow feature serving | Check Redis connection pooling, add caching |
| Point-in-time join incorrect | Verify watermarks, check for timezone issues |

---

## Milestone Checklist

- [ ] Phase 1: `make dev-up` starts all services, verify_setup.py passes
- [ ] Phase 2: Kafka UI shows messages flowing, schemas registered
- [ ] Phase 3: Features appear in Redis within 2 minutes of events
- [ ] Phase 4: Training data generation passes point-in-time tests
- [ ] Phase 5: API responds in <10ms p99 under load
- [ ] Phase 6: Grafana dashboard shows all metrics, drift alerts working
- [ ] Phase 7: Demo notebooks run end-to-end, documentation complete
