# 🔥 FeatureForge

**Production-grade real-time feature platform for ML systems**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![CI](https://github.com/YOUR_USERNAME/featureforge/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/featureforge/actions)

<p align="center">
  <img src="docs/assets/architecture-overview.png" alt="FeatureForge Architecture" width="800"/>
</p>

## The Problem

Every company with ML in production faces the same bottleneck: **getting features from raw data to model inference consistently, quickly, and reliably.**

- 🔄 **Training-Serving Skew**: Features computed differently in notebooks vs production
- ⏰ **Stale Features**: Batch jobs run nightly, models see 24-hour-old data
- 📊 **Data Leakage**: Training data accidentally includes future information
- 🔍 **No Observability**: Model degrades, nobody knows if it's data or model

**FeatureForge solves this** with a unified platform for streaming and batch features, online and offline serving, and production-grade observability.

## ✨ Features

| Capability | Description |
|------------|-------------|
| **Streaming Features** | Kafka → Spark Streaming → Redis in <1 minute |
| **Batch Features** | dbt transformations with Delta Lake storage |
| **Online Serving** | <10ms p99 latency via Redis |
| **Offline Serving** | Point-in-time correct training data generation |
| **Feature Registry** | Centralized definitions, lineage, versioning |
| **Drift Detection** | Automatic alerts when distributions shift |
| **Data Quality** | Great Expectations integration |

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/featureforge.git
cd featureforge

# Start all services
make dev-up

# Verify setup
make verify

# Generate sample data
make generate-data

# View features in action
open http://localhost:8080  # Kafka UI
open http://localhost:3000  # Grafana Dashboard
```

### Option 2: Local Development

```bash
# Prerequisites: Python 3.11+, Docker, Make

# Install dependencies
pip install -e ".[dev]"

# Start infrastructure only
make infra-up

# Run streaming pipeline
make spark-streaming

# Start API server
make api-serve
```

## 📊 Demo: Real-Time Fraud Detection

See FeatureForge in action with our fraud detection demo:

```bash
# Start the demo environment
cd examples/fraud_detection
make demo

# This will:
# 1. Generate realistic transaction data
# 2. Compute features in real-time
# 3. Serve features via API
# 4. Show drift detection in action
```

**What you'll see:**
- Transactions flowing through Kafka (50k events/sec simulated)
- Features computed in <1 minute
- API responses in <10ms
- Drift alerts when fraud patterns change

📺 **[Watch the video walkthrough](https://youtube.com/YOUR_VIDEO)** (5 min)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                              │
│   CDC (Debezium)  │  App Events  │  Batch (S3)  │  APIs         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMING INGESTION                           │
│              Apache Kafka + Schema Registry                      │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
┌──────────────────────┐        ┌──────────────────────┐
│   STREAMING COMPUTE  │        │    BATCH COMPUTE     │
│   Spark Streaming    │        │    Spark + dbt       │
│   <1 min latency     │        │    Hourly/Daily      │
└──────────────────────┘        └──────────────────────┘
              │                               │
              └───────────────┬───────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FEATURE STORE                              │
│  ┌─────────────────┐              ┌─────────────────┐           │
│  │  ONLINE STORE   │              │  OFFLINE STORE  │           │
│  │     Redis       │              │   Delta Lake    │           │
│  │    <10ms p99    │              │  Point-in-time  │           │
│  └─────────────────┘              └─────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SERVING LAYER                               │
│         FastAPI  │  Training Export  │  Feature Registry         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        CONSUMERS                                 │
│    ML Training  │  Real-Time Inference  │  Analytics             │
└─────────────────────────────────────────────────────────────────┘
```

[View detailed architecture →](docs/architecture.md)

## 🔧 API Reference

### Get Features for Entity

```bash
curl http://localhost:8000/features/user/user_123
```

```json
{
  "entity_id": "user_123",
  "features": {
    "events_last_hour": 45,
    "spend_last_hour": 234.50,
    "avg_transaction_amount": 52.11,
    "unique_merchants_24h": 8
  },
  "feature_timestamp": "2026-01-29T10:30:00Z",
  "latency_ms": 7
}
```

### Generate Training Data

```bash
curl -X POST http://localhost:8000/training/generate \
  -H "Content-Type: application/json" \
  -d '{
    "label_source": "s3://bucket/labels.parquet",
    "feature_groups": ["user_features"],
    "start_date": "2025-01-01",
    "end_date": "2025-12-31"
  }'
```

[View full API documentation →](docs/api-reference.md)

## 📈 Performance

Benchmarked on AWS (m5.xlarge instances):

| Metric | Target | Achieved |
|--------|--------|----------|
| Online serving p99 | <10ms | **7ms** |
| Feature freshness | <1 min | **45 sec** |
| Throughput | 10k req/s | **12k req/s** |
| Training data generation (1M rows) | <10 min | **6 min** |

[View benchmark methodology →](docs/benchmarks.md)

## 🗺️ Roadmap

- [x] Streaming feature computation
- [x] Online/offline feature stores
- [x] Point-in-time training data
- [x] Drift detection
- [ ] Feature versioning (v0.2)
- [ ] Multi-tenant support (v0.3)
- [ ] Kubernetes operator (v0.4)
- [ ] Web UI for feature exploration (v0.5)

[View full roadmap →](ROADMAP.md)

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) first.

```bash
# Setup development environment
make dev-setup

# Run tests
make test

# Run linting
make lint
```

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Getting Started](docs/getting-started.md) | First-time setup guide |
| [Architecture](docs/architecture.md) | System design deep-dive |
| [API Reference](docs/api-reference.md) | Full API documentation |
| [Deployment](docs/deployment.md) | Production deployment guide |
| [FAQ](docs/faq.md) | Frequently asked questions |

## 🙏 Acknowledgments

Inspired by:
- [Tecton](https://tecton.ai) - Enterprise feature platform
- [Feast](https://feast.dev) - Open source feature store
- [Uber Michelangelo](https://eng.uber.com/michelangelo-machine-learning-platform/) - ML platform

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

<p align="center">
  <b>Built by <a href="https://github.com/YOUR_USERNAME">Your Name</a></b><br>
  <i>Data Engineer | ML Infrastructure | Open Source</i>
</p>

<p align="center">
  <a href="https://linkedin.com/in/YOUR_PROFILE">LinkedIn</a> •
  <a href="https://twitter.com/YOUR_HANDLE">Twitter</a> •
  <a href="mailto:your@email.com">Email</a>
</p>
