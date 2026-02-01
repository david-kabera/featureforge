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

## v0.2.0 - Feature Versioning (Q2 2026)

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

## v0.3.0 - Multi-Tenant Support (Q3 2026)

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

## v0.4.0 - Kubernetes Operator (Q4 2026)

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

## v0.5.0 - Web UI (Q1 2027)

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

| Version | Target Date | Status |
|---------|-------------|--------|
| v0.1.0 | Q1 2026 | ✅ Released |
| v0.2.0 | Q2 2026 | 🚧 In Progress |
| v0.3.0 | Q3 2026 | 📋 Planned |
| v0.4.0 | Q4 2026 | 📋 Planned |
| v0.5.0 | Q1 2027 | 📋 Planned |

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
