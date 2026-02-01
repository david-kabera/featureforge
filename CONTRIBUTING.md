# Contributing to FeatureForge

First off, thank you for considering contributing to FeatureForge! 🎉

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Pull Request Process](#pull-request-process)
- [Style Guidelines](#style-guidelines)
- [Testing](#testing)
- [Documentation](#documentation)

## Code of Conduct

This project adheres to the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## Getting Started

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Make
- Git

### Development Setup

```bash
# 1. Fork the repository on GitHub

# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/featureforge.git
cd featureforge

# 3. Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/featureforge.git

# 4. Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# 5. Install development dependencies
pip install -e ".[dev]"

# 6. Install pre-commit hooks
pre-commit install

# 7. Start infrastructure
make dev-up

# 8. Verify setup
make verify
```

## How to Contribute

### Reporting Bugs

Before creating a bug report, please check existing issues. When creating a bug report, include:

- **Clear title** describing the issue
- **Steps to reproduce** the behavior
- **Expected behavior** vs actual behavior
- **Environment details** (OS, Python version, Docker version)
- **Logs** if applicable

Use the [bug report template](.github/ISSUE_TEMPLATE/bug_report.md).

### Suggesting Features

Feature requests are welcome! Please:

- Check if the feature is already on our [roadmap](ROADMAP.md)
- Use the [feature request template](.github/ISSUE_TEMPLATE/feature_request.md)
- Explain the use case and why it's valuable

### Your First Contribution

Look for issues labeled:
- `good first issue` - Simple issues for newcomers
- `help wanted` - Issues where we need community help

### Areas We Need Help

| Area | Skills Needed | Priority |
|------|---------------|----------|
| Documentation | Technical writing | High |
| Testing | Python, pytest | High |
| Kubernetes deployment | K8s, Helm | Medium |
| Web UI | React, TypeScript | Medium |
| Performance optimization | Spark, Redis | Low |

## Pull Request Process

### 1. Create a Branch

```bash
# Update main
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Changes

- Follow the [style guidelines](#style-guidelines)
- Add tests for new functionality
- Update documentation as needed

### 3. Test Your Changes

```bash
# Run all tests
make test

# Run specific tests
pytest tests/unit/test_your_module.py -v

# Run linting
make lint

# Run type checking
make typecheck
```

### 4. Commit Your Changes

We use [Conventional Commits](https://www.conventionalcommits.org/):

```bash
# Format: type(scope): description

git commit -m "feat(streaming): add windowed aggregation support"
git commit -m "fix(api): handle missing entity gracefully"
git commit -m "docs(readme): update installation instructions"
git commit -m "test(offline): add point-in-time join edge cases"
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

### 5. Push and Create PR

```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub using our [PR template](.github/PULL_REQUEST_TEMPLATE.md).

### 6. Code Review

- Address reviewer feedback
- Keep the PR focused on one thing
- Be patient - maintainers are volunteers

## Style Guidelines

### Python

- **Formatter**: Black (line length 88)
- **Linter**: Ruff
- **Type hints**: Required on all public functions
- **Docstrings**: Google style

```python
def compute_features(
    events: pd.DataFrame,
    window_size: timedelta,
    aggregations: list[str],
) -> pd.DataFrame:
    """Compute windowed aggregation features.

    Args:
        events: DataFrame with event data. Must have 'timestamp' column.
        window_size: Size of the aggregation window.
        aggregations: List of aggregation functions ('sum', 'count', 'avg').

    Returns:
        DataFrame with computed features, one row per entity.

    Raises:
        ValueError: If events DataFrame is missing required columns.

    Example:
        >>> features = compute_features(events, timedelta(hours=1), ['sum', 'count'])
    """
```

### SQL (dbt)

- Use lowercase for keywords
- Use meaningful CTEs
- Add comments for complex logic

```sql
-- models/features/user_lifetime_features.sql

with transactions as (
    select * from {{ ref('stg_transactions') }}
),

aggregated as (
    select
        user_id,
        count(*) as lifetime_transactions,
        sum(amount) as lifetime_spend,
        avg(amount) as avg_transaction_amount
    from transactions
    group by user_id
)

select * from aggregated
```

### Commits

- Use present tense ("Add feature" not "Added feature")
- Keep subject line under 50 characters
- Reference issues when applicable (`Fixes #123`)

## Testing

### Test Structure

```
tests/
├── unit/              # Fast, isolated tests
├── integration/       # Tests with real services
├── e2e/              # Full system tests
└── load/             # Performance tests
```

### Writing Tests

```python
# tests/unit/test_feature_computation.py

import pytest
from src.compute.features import compute_windowed_aggregation

class TestWindowedAggregation:
    """Tests for windowed aggregation feature computation."""

    def test_sum_aggregation_basic(self, sample_events):
        """Sum aggregation correctly totals amounts in window."""
        result = compute_windowed_aggregation(
            sample_events,
            window_size=timedelta(hours=1),
            aggregation="sum"
        )
        assert result["amount_sum"] == 150.0

    def test_handles_empty_window(self, sample_events):
        """Returns zero for windows with no events."""
        result = compute_windowed_aggregation(
            sample_events,
            window_size=timedelta(minutes=1),
            aggregation="count"
        )
        assert result["count"] == 0

    @pytest.mark.parametrize("agg", ["sum", "count", "avg", "max", "min"])
    def test_supports_all_aggregation_types(self, sample_events, agg):
        """All standard aggregation types are supported."""
        result = compute_windowed_aggregation(
            sample_events,
            window_size=timedelta(hours=1),
            aggregation=agg
        )
        assert f"{agg}" in result or "amount" in str(result.keys())
```

### Running Tests

```bash
# All tests
make test

# Unit tests only (fast)
make test-unit

# Integration tests (requires Docker)
make test-integration

# With coverage
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

## Documentation

### Updating Docs

- API changes → Update `docs/api-reference.md`
- New features → Add to `docs/` and update `README.md`
- Architecture changes → Update `docs/architecture.md`

### Building Docs Locally

```bash
# Install docs dependencies
pip install -e ".[docs]"

# Build and serve
mkdocs serve

# View at http://localhost:8000
```

## Questions?

- Open a [Discussion](https://github.com/YOUR_USERNAME/featureforge/discussions)
- Join our [Discord](https://discord.gg/YOUR_INVITE) (coming soon)
- Email: your@email.com

---

Thank you for contributing! 🙌
