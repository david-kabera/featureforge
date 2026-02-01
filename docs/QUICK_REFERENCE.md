# FeatureForge: Quick Reference Card

## 🚀 Getting Started with Claude Code

### Initial Setup
```bash
# 1. Create project
mkdir -p ~/projects/featureforge && cd ~/projects/featureforge
git init

# 2. Start Claude Code
claude

# 3. Initialize project
/init

# 4. Copy CLAUDE.md from docs to project root
cp docs/CLAUDE.md ./CLAUDE.md
```

### Essential Commands
| Action | Command |
|--------|---------|
| Switch to plan mode | `Shift+Tab` (twice) |
| Compact context | `/compact Focus on [current task]` |
| Resume session | `claude --resume` |
| Continue last | `claude --continue` |
| Toggle verbose | `Ctrl+O` |

---

## 📁 Files to Share with Claude Code

### Required Files
1. **CLAUDE.md** - Project context (copy to project root)
2. **WHY_FEATUREFORGE.md** - Business case reference
3. **CLAUDE_CODE_IMPLEMENTATION_GUIDE.md** - Phase-by-phase prompts

### Project Structure Reference
```
featureforge/
├── CLAUDE.md              ← Claude Code reads this automatically
├── src/
│   ├── ingestion/         # Kafka producers
│   ├── compute/           # Spark jobs
│   ├── feature_store/     # Online/offline stores
│   ├── serving/           # FastAPI
│   └── observability/     # Monitoring
├── infra/                 # Docker, Terraform
├── tests/
├── examples/
└── docs/
```

---

## 🎯 Phase Summary

| Phase | Duration | Key Deliverable |
|-------|----------|-----------------|
| 1. Environment | Week 1 | Docker Compose working |
| 2. Ingestion | Weeks 2-3 | Kafka + Schema Registry |
| 3. Streaming | Weeks 4-6 | Spark → Redis pipeline |
| 4. Offline | Weeks 7-9 | Point-in-time joins |
| 5. Serving | Weeks 10-12 | <10ms API |
| 6. Observability | Weeks 13-15 | Drift detection |
| 7. Demo | Weeks 16-20 | Polished demos |

---

## 💡 Prompt Templates

### Starting a Phase
```
I'm starting Phase [N]: [Name] of FeatureForge.

Goal: [Phase goal from implementation guide]

Please:
1. Review the CLAUDE.md for project context
2. Create the files needed for this phase
3. Include tests
4. Verify it works
```

### When Stuck
```
The [component] isn't working correctly. 

Current behavior: [what's happening]
Expected behavior: [what should happen]

Please diagnose and fix. Check the logs in [location] first.
```

### Code Review
```
Review src/[path] for:
1. Correctness against requirements
2. Error handling
3. Performance
4. Test coverage

Suggest improvements but don't change anything yet.
```

---

## ⚠️ Common Gotchas

| Problem | Solution |
|---------|----------|
| Context too large | `/compact Focus on current task only` |
| Claude forgot earlier code | Reference specific file paths |
| Wrong patterns used | Point to existing code as example |
| Tests not running | Check pytest configuration in pyproject.toml |

---

## 📊 Success Metrics

| Metric | Target | How to Verify |
|--------|--------|---------------|
| Online latency | <10ms p99 | `make load-test` |
| Feature freshness | <1 minute | Check Redis timestamps |
| Training correctness | No leakage | Point-in-time tests pass |
| Test coverage | >80% | `pytest --cov` |

---

## 🔗 Key Technologies

| Layer | Tech | Documentation |
|-------|------|---------------|
| Streaming | Kafka | confluent.io/docs |
| Compute | PySpark | spark.apache.org/docs |
| Online Store | Redis | redis.io/docs |
| Offline Store | Delta Lake | delta.io/docs |
| API | FastAPI | fastapi.tiangolo.com |
| Quality | Great Expectations | greatexpectations.io |

---

## 📝 Daily Workflow

```bash
# Morning: Start environment
cd ~/projects/featureforge
make dev-up
claude

# Work: Use phase-specific prompts
# See CLAUDE_CODE_IMPLEMENTATION_GUIDE.md

# End of day: Commit and compact
git add -A && git commit -m "feat: [description]"
/compact Completed [what you did], next is [what's next]
```

---

## 🎉 You're Ready!

1. Copy these docs to your project
2. Start with Phase 1
3. Use the implementation guide for prompts
4. Reference WHY_FEATUREFORGE.md when explaining to others

**Remember**: This project demonstrates you can architect production ML infrastructure. Build it well, document it thoroughly, and you'll stand out.
