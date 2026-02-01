# Deploying FeatureForge for Live Demo

This guide covers how to deploy FeatureForge so you have a **live, working demo** to show recruiters and the community.

## Deployment Options

| Option | Cost | Complexity | Best For |
|--------|------|------------|----------|
| Railway | ~$20/mo | Low | Quick demo |
| AWS Free Tier | Free (1 year) | Medium | Full control |
| DigitalOcean | ~$40/mo | Medium | Balance of cost/control |
| Local + ngrok | Free | Low | Quick interviews |

---

## Option 1: Railway (Recommended for Quick Demo)

Railway provides one-click deployment with managed Redis and PostgreSQL.

### Step 1: Prepare for Railway

```bash
# Create railway.json in project root
cat > railway.json << 'EOF'
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "infra/docker/Dockerfile.api"
  },
  "deploy": {
    "healthcheckPath": "/health",
    "restartPolicyType": "ON_FAILURE"
  }
}
EOF
```

### Step 2: Deploy

1. Go to [railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub"
3. Select your FeatureForge repository
4. Add services:
   - Redis (from Railway templates)
   - Your API (from repo)

### Step 3: Configure Environment Variables

```
REDIS_URL=redis://default:xxx@redis.railway.internal:6379
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Step 4: Get Your Demo URL

Railway provides a URL like: `featureforge-production.up.railway.app`

**Demo Command:**
```bash
curl https://featureforge-production.up.railway.app/features/user/demo_user_001
```

---

## Option 2: AWS Free Tier (Full Control)

For a more impressive demo with the full stack.

### Architecture on AWS

```
┌─────────────────────────────────────────────────────────┐
│                        AWS                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │    EC2      │  │ ElastiCache │  │     S3      │     │
│  │  (t3.micro) │  │   (Redis)   │  │ (Delta Lake)│     │
│  │  API + Spark│  │   Free Tier │  │  Free Tier  │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
│         │                │                │             │
│         └────────────────┼────────────────┘             │
│                          │                              │
│                 ┌────────┴────────┐                     │
│                 │  API Gateway    │                     │
│                 │ (Custom Domain) │                     │
│                 └─────────────────┘                     │
└─────────────────────────────────────────────────────────┘
```

### Step 1: Terraform Setup

```bash
cd infra/terraform/aws

# Initialize Terraform
terraform init

# Review plan
terraform plan -var="environment=demo"

# Deploy
terraform apply -var="environment=demo"
```

### Step 2: Deploy Application

```bash
# SSH to EC2 instance
ssh -i ~/.ssh/featureforge-demo.pem ec2-user@<EC2_IP>

# Clone and start
git clone https://github.com/YOUR_USERNAME/featureforge.git
cd featureforge
docker-compose -f infra/docker-compose.prod.yml up -d
```

### Step 3: Configure Domain (Optional)

1. Register domain or use Route 53
2. Point A record to EC2 Elastic IP
3. Enable HTTPS via Let's Encrypt

### Monthly Cost (Free Tier)

| Service | Free Tier Limit | Estimated Cost |
|---------|----------------|----------------|
| EC2 t3.micro | 750 hours | $0 |
| ElastiCache | 750 hours | $0 |
| S3 | 5GB | $0 |
| **Total** | | **$0** |

*After free tier expires: ~$30-50/month*

---

## Option 3: Local + ngrok (For Interviews)

The fastest way to demo during a live interview.

### Step 1: Start Local Environment

```bash
cd featureforge
make dev-up

# Generate demo data
make generate-demo-data
```

### Step 2: Expose via ngrok

```bash
# Install ngrok
brew install ngrok  # or download from ngrok.com

# Expose API
ngrok http 8000
```

### Step 3: Share URL

ngrok gives you a URL like: `https://abc123.ngrok.io`

Share this in the interview:
```bash
curl https://abc123.ngrok.io/features/user/demo_user_001
```

**Pros**: Free, instant, no deployment needed
**Cons**: URL changes each time, requires your laptop running

---

## Demo Data Setup

For any deployment option, populate with realistic demo data:

```bash
# Generate 1000 users with 30 days of history
python scripts/generate_demo_data.py \
  --users 1000 \
  --days 30 \
  --events-per-user 100

# Verify data is loaded
curl $DEMO_URL/features/user/demo_user_001
```

Expected response:
```json
{
  "entity_id": "demo_user_001",
  "features": {
    "events_last_hour": 12,
    "events_last_24h": 156,
    "spend_last_hour": 45.99,
    "avg_transaction_amount": 32.50,
    "unique_merchants_24h": 5
  },
  "feature_timestamp": "2026-01-29T10:30:00Z",
  "latency_ms": 7
}
```

---

## Grafana Dashboard (Optional but Impressive)

Deploy Grafana for visual demo:

### On Railway
Add Grafana service, configure data source to Prometheus.

### On AWS
```bash
# In docker-compose.prod.yml, Grafana is included
# Access at: http://<your-domain>:3000
# Default login: admin/admin
```

### Dashboard Shows:
- Real-time feature computation rate
- API latency percentiles
- Feature freshness
- Drift detection alerts

**Screenshot for README:**
Take a screenshot of your running Grafana dashboard and add to `docs/assets/`.

---

## Pre-Interview Checklist

Before any recruiter demo:

- [ ] Demo URL is accessible
- [ ] API responds in <10ms
- [ ] Demo data is fresh (run `make generate-demo-data`)
- [ ] Grafana dashboard shows activity
- [ ] You've practiced the walkthrough (see next section)

---

## Demo Script for Recruiters

### 30-Second Pitch
> "FeatureForge is a real-time feature platform I built to solve the training-serving skew problem in ML systems. It ingests events through Kafka, computes features with Spark Streaming, and serves them in under 10 milliseconds. Let me show you."

### Live Demo (2 minutes)

```bash
# 1. Show real-time feature lookup
curl $DEMO_URL/features/user/demo_user_001 | jq

# 2. Show low latency
"Notice the latency_ms field - that's 7 milliseconds for a Redis lookup."

# 3. Show batch endpoint
curl "$DEMO_URL/features/batch" \
  -H "Content-Type: application/json" \
  -d '{"entity_ids": ["demo_user_001", "demo_user_002", "demo_user_003"]}' | jq

# 4. Show Grafana (if deployed)
"Here's the real-time monitoring dashboard showing feature freshness and API latency."
```

### Follow-Up Questions to Expect

| Question | Your Answer |
|----------|-------------|
| "How do you handle training-serving skew?" | "Point-in-time joins ensure training data only sees features as they existed at prediction time." |
| "What's the latency?" | "<10ms p99 for online serving, <1 minute for feature freshness." |
| "How would this scale?" | "Kafka partitioning for ingestion, Spark parallelism for compute, Redis cluster for serving." |
| "What would you add next?" | "Feature versioning and a web UI for feature discovery." |

---

## Keeping Demo Alive

### Railway
- Free tier includes 500 hours/month
- Set up a cron job to ping the endpoint every 5 minutes to prevent sleep

### AWS
- Use CloudWatch to monitor uptime
- Set billing alerts at $5 and $20

### Cost Optimization
```bash
# Scale down when not demoing
terraform apply -var="instance_type=t3.nano"

# Scale up for demo
terraform apply -var="instance_type=t3.small"
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| API returns 502 | Check if container is running: `docker ps` |
| High latency | Verify Redis is warm, check network |
| No data | Run `make generate-demo-data` |
| CORS errors | Add your domain to allowed origins |

---

## Summary

| Scenario | Recommended Deployment |
|----------|----------------------|
| Quick portfolio demo | Railway |
| Full recruiter presentation | AWS Free Tier |
| Live interview | Local + ngrok |
| Production-grade demo | AWS with Terraform |

**Most Important**: Have a working, live demo URL ready. Nothing impresses recruiters more than `curl https://your-demo.com/features/user/123` returning real data in 7ms.
