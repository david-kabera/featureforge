# FeatureForge Roadmap

This roadmap outlines the planned development of FeatureForge. Priorities may shift based on community feedback.

## Current Version: v0.1.0 (MVP)

✅ **Completed**
- [x] Streaming ingestion via Kafka
- [x] Spark Structured Streaming feature computation
- [x] Redis online store (<10ms serving)
- [x] Delta Lake offline store
- [x] Point-in-time training data generation
- [x] FastAPI serving layer
- [x] Basic drift detection
- [x] Great Expectations integration
- [x] Docker Compose local development
- [x] Fraud detection demo

---

## v0.2.0 - LLM Feature Layer (Q3 2026)

**Theme**: Extend FeatureForge into the LLM era — vector features, embedding pipelines, and LLM observability as first-class platform primitives.

- [ ] **LLM Event Schemas**
  - `LLMRequestEvent` / `LLMResponseEvent` — prompt tokens, latency, cost, finish reason
  - `EvalEvent` — evaluation scores as structured features (LLM-as-judge, golden datasets)
  - `RAGQueryEvent` — retrieval queries, retrieved docs, relevance scores
  - `EmbeddingEvent` — text → vector lineage and metadata

- [ ] **Vector Store Backend**
  - Qdrant-backed `VectorStore` with the same interface discipline as `RedisStore`
  - ANN search serving at <10ms p99 for up to 1M vectors
  - `VectorStoreSettings` config class (`VECTOR_*` env prefix)
  - Qdrant service added to `docker-compose.yml`

- [ ] **Embedding Pipeline**
  - `embedding_processor.py` Spark job: consumes `EmbeddingEvent` → generates vectors → writes to Qdrant
  - Pluggable embedding model interface (local mock for dev, remote model for prod)
  - Schema registry integration for embedding events

- [ ] **LLM Metrics Processor**
  - `llm_metrics_processor.py` Spark streaming job
  - Windowed features: `avg_latency_5m`, `p99_latency_5m`, `total_cost_1h`, `error_rate_5m`, `tokens_per_request`
  - Writes to Redis alongside classical ML features — same serving path

- [ ] **New Serving Endpoints**
  - `POST /features/embedding/search` — semantic similarity search (text → top-k)
  - `GET /features/llm/{model_id}/metrics` — real-time LLM quality features
  - `GET /features/eval/{experiment_id}` — evaluation scores as retrievable features

- [ ] **Settings and Config**
  - `VectorStoreSettings` with Qdrant host/port/collection configuration
  - `LLMObservabilitySettings` with per-model cost-per-token and eval thresholds

**Target**: One platform serving both classical ML features and LLM application features. No separate vector database to operate.

---

## v0.3.0 - Feature Versioning (Q4 2026)

**Theme**: Production-grade feature management

- [ ] **Feature Versioning**
  - Version features independently of code
  - Support multiple versions in production
  - Gradual migration between versions
  
- [ ] **Enhanced Registry**
  - Feature lineage visualization
  - Impact analysis (which models use which features)
  - Deprecation workflow
  
- [ ] **Backfill System**
  - Automated backfill for new features
  - Progress tracking and retry
  - Resource-aware scheduling

**Target**: Make feature management as mature as code management.

---

## v0.4.0 - Multi-Tenant Support (Q1 2027)

**Theme**: Enterprise readiness

- [ ] **Namespace Isolation**
  - Separate feature sets per team/project
  - Cross-namespace sharing with permissions
  
- [ ] **Access Control**
  - RBAC for features and feature groups
  - Audit logging
  - Integration with OAuth/OIDC
  
- [ ] **Resource Quotas**
  - Per-namespace compute limits
  - Storage quotas
  - Rate limiting per tenant

**Target**: Support multiple teams in a single deployment.

---

## v0.5.0 - Kubernetes Operator (Q3 2027)

**Theme**: Cloud-native deployment

- [ ] **FeatureForge Operator**
  - CRDs for FeatureGroup, FeatureJob, FeatureStore
  - Declarative feature definitions
  - GitOps-friendly
  
- [ ] **Helm Charts**
  - Production-ready Helm chart
  - High availability configurations
  - Multi-region support
  
- [ ] **Autoscaling**
  - HPA for API layer
  - KEDA integration for Spark jobs
  - Predictive scaling based on event volume

**Target**: Deploy FeatureForge with `helm install`.

---

## v0.6.0 - Web UI (Q4 2027)

**Theme**: Self-service feature exploration

- [ ] **Feature Catalog UI**
  - Browse and search features
  - View statistics and distributions
  - Preview feature values
  
- [ ] **Feature Builder**
  - Visual feature definition
  - SQL-based feature creation
  - Validation before deployment
  
- [ ] **Monitoring Dashboard**
  - Real-time feature health
  - Drift visualization
  - SLA tracking

**Target**: Non-engineers can explore and create features.

---

## Future Ideas (Backlog)

These are ideas we're considering but haven't scheduled:

### Feature Computation
- [ ] Flink alternative to Spark Streaming
- [ ] On-demand feature computation
- [ ] Feature transformations as UDFs
- [ ] SQL-based feature definitions

### Storage
- [ ] Cassandra/ScyllaDB online store option
- [ ] Apache Iceberg offline store option
- [ ] Feature caching layer

### ML Integration
- [ ] MLflow integration
- [ ] Kubeflow Pipelines integration
- [ ] SageMaker Feature Store sync
- [ ] Native vector feature support

### Observability
- [ ] Advanced anomaly detection
- [ ] Automated root cause analysis
- [ ] Cost attribution per feature

### Developer Experience
- [ ] Python SDK improvements
- [ ] REST SDK for other languages
- [ ] Local development mode (no Docker)
- [ ] Feature testing framework

---

## How to Influence the Roadmap

1. **Vote on Issues**: Use 👍 reactions on GitHub issues
2. **Open Feature Requests**: Use the feature request template
3. **Discuss**: Join our [Discussions](https://github.com/YOUR_USERNAME/featureforge/discussions)
4. **Contribute**: PRs for roadmap items are always welcome!

---

## Release Schedule

| Version | Theme | Target Date | Status |
|---------|-------|-------------|--------|
| v0.1.0 | Classical ML Feature Store | Q1 2026 | ✅ Released |
| v0.2.0 | LLM Feature Layer | Q3 2026 | 🚧 In Progress |
| v0.3.0 | Feature Versioning | Q4 2026 | 📋 Planned |
| v0.4.0 | Multi-Tenant Support | Q2 2027 | 📋 Planned |
| v0.5.0 | Kubernetes Operator | Q3 2027 | 📋 Planned |
| v0.6.0 | Web UI | Q4 2027 | 📋 Planned |

---

## Contributing to Roadmap Items

Want to help build a roadmap item? Here's how:

1. Comment on the relevant GitHub issue
2. We'll discuss approach and scope
3. You implement with guidance
4. PR review and merge

High-impact areas where we need help:
- **Documentation**: Always valuable
- **Testing**: Especially integration tests
- **Kubernetes**: If you have K8s experience
- **UI**: If you have React experience

---

*Last updated: January 2026*
