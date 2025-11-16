# LinkedIn Outreach Automation - Complete Setup Guide

This guide will walk you through setting up the entire LinkedIn outreach automation system from scratch.

## 📋 Prerequisites

Before you begin, ensure you have:

- ✅ **Docker Desktop** installed ([download](https://www.docker.com/products/docker-desktop))
- ✅ **Git** installed
- ✅ **LinkedIn account** (2FA disabled for automation)
- ✅ **Basic terminal/command line** knowledge
- ✅ **10 GB free disk space**

## 🚀 Quick Start (5 Minutes)

### Step 1: Clone Repository

```bash
cd Outreach-
```

### Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env  # or use any text editor
```

**Required changes in `.env`:**
```bash
# Your LinkedIn credentials
LINKEDIN_EMAIL=your-email@example.com
LINKEDIN_PASSWORD=your-password

# Generate secure keys (use: openssl rand -hex 32)
API_SECRET_KEY=<generate-random-32-char-key>
N8N_ENCRYPTION_KEY=<generate-random-32-char-key>

# Database password
POSTGRES_PASSWORD=<choose-secure-password>
```

### Step 3: Start Services

```bash
# Start all containers
docker-compose up -d

# Wait ~2 minutes for services to initialize

# Check status
docker-compose ps
```

You should see 4 containers running:
- `postgres` (Database)
- `linkedin-service` (Python API)
- `n8n` (Workflow automation)
- `redis` (Cache/queue)

### Step 4: Initialize Database

```bash
# Run database initialization
docker-compose exec linkedin-service python init_db.py
```

### Step 5: Access Services

Open in your browser:

1. **API Documentation**: http://localhost:8000/docs
2. **n8n Dashboard**: http://localhost:5678

## 📖 Detailed Setup Instructions

### 1. LinkedIn Authentication

#### Login via API:

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "password": "your-password"
  }'
```

**Expected Response:**
```json
{
  "message": "Successfully logged in to LinkedIn",
  "success": true,
  "data": {
    "email": "your-email@example.com",
    "session_active": true
  }
}
```

#### Verify Session:

```bash
curl http://localhost:8000/auth/status
```

### 2. Configure n8n

#### First Time Setup:

1. Navigate to http://localhost:5678
2. Create your admin account:
   - **Email**: Your email
   - **Password**: Choose strong password
   - **First Name**: Your name

#### Add Credentials:

1. Click **Settings** (bottom left)
2. Click **Credentials**
3. Click **Add Credential**

**Add HTTP Credential:**
- Type: **HTTP Request**
- Name: `LinkedIn API`
- Authentication: `None`
- Click **Save**

**Add PostgreSQL Credential:**
- Type: **PostgreSQL**
- Name: `LinkedIn Database`
- Host: `postgres`
- Port: `5432`
- Database: `linkedin_outreach`
- User: (from `.env` POSTGRES_USER)
- Password: (from `.env` POSTGRES_PASSWORD)
- Click **Save**

### 3. Import Prospects

#### Option A: Via API (Recommended for Testing)

```bash
curl -X POST "http://localhost:8000/prospects" \
  -H "Content-Type: application/json" \
  -d '{
    "linkedin_url": "https://www.linkedin.com/in/example-profile",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Example Corp",
    "title": "Software Engineer",
    "tags": ["test", "prospect"]
  }'
```

#### Option B: Bulk Import from CSV

Create `prospects.json`:
```json
[
  {
    "linkedin_url": "https://www.linkedin.com/in/person1",
    "first_name": "Jane",
    "last_name": "Smith",
    "company": "Tech Co",
    "title": "Product Manager"
  },
  {
    "linkedin_url": "https://www.linkedin.com/in/person2",
    "first_name": "Bob",
    "last_name": "Johnson",
    "company": "Startup Inc",
    "title": "CEO"
  }
]
```

Import:
```bash
curl -X POST "http://localhost:8000/prospects/bulk/import" \
  -H "Content-Type: application/json" \
  -d @prospects.json
```

#### Option C: Google Sheets Integration (via n8n)

See `n8n-workflows/workflow-template-instructions.md` for Google Sheets workflow.

### 4. Create Message Templates

Templates are auto-created during initialization. View them:

```bash
curl http://localhost:8000/prospects
```

Or create custom template via API documentation at http://localhost:8000/docs

### 5. Set Up Your First Campaign

#### Via Database (SQL):

```bash
docker-compose exec postgres psql -U linkedin_user -d linkedin_outreach
```

```sql
-- View existing campaigns
SELECT * FROM campaigns;

-- Update campaign status
UPDATE campaigns SET status = 'active' WHERE id = 1;
```

#### Via n8n Workflow:

Import and configure the "Connection Outreach" workflow from `n8n-workflows/`

### 6. Build n8n Workflows

Follow the instructions in:
- `n8n-workflows/workflow-template-instructions.md`

**Recommended Order:**
1. Build "Daily Connection Outreach" workflow first
2. Test with manual trigger
3. Once working, enable schedule trigger
4. Add follow-up workflows

### 7. Test the System

#### Test 1: Send Single Connection Request

```bash
curl -X POST "http://localhost:8000/connections/request" \
  -H "Content-Type: application/json" \
  -d '{
    "prospect_id": 1,
    "template_id": 1
  }'
```

#### Test 2: Check Outreach History

```bash
curl http://localhost:8000/connections/history/1
```

#### Test 3: Run n8n Workflow Manually

1. Open workflow in n8n
2. Click "Execute Workflow" button (top right)
3. Check execution log for results

## 🔧 Configuration & Optimization

### Adjust Rate Limits

Edit `.env`:
```bash
MAX_CONNECTIONS_PER_DAY=20  # LinkedIn limit: ~25/day
MAX_MESSAGES_PER_DAY=50
MIN_DELAY_SECONDS=120  # 2 minutes
MAX_DELAY_SECONDS=300  # 5 minutes
```

Restart services:
```bash
docker-compose restart linkedin-service
```

### Enable Headless Browser (Production)

Edit `.env`:
```bash
HEADLESS_BROWSER=true  # No browser window
```

### Add AI Personalization (Optional)

Edit `.env`:
```bash
OPENAI_API_KEY=sk-your-key-here
# or
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Then use AI nodes in n8n workflows for dynamic message generation.

### Enable Notifications

**Slack:**
```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

**Email:**
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 📊 Monitoring & Analytics

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f linkedin-service

# Last 100 lines
docker-compose logs --tail=100 linkedin-service
```

### Check Database

```bash
# Connect to database
docker-compose exec postgres psql -U linkedin_user -d linkedin_outreach

# Useful queries
SELECT COUNT(*) FROM prospects;
SELECT COUNT(*) FROM outreach_history WHERE status = 'sent';
SELECT * FROM analytics ORDER BY date DESC LIMIT 7;
```

### Monitor n8n Executions

1. Open n8n: http://localhost:5678
2. Click **Executions** (left sidebar)
3. View execution history, logs, and errors

### Health Checks

```bash
# API health
curl http://localhost:8000/health

# n8n health
curl http://localhost:5678/healthz

# Database health
docker-compose exec postgres pg_isready
```

## 🛠️ Troubleshooting

### Issue: LinkedIn Login Fails

**Symptoms**: "Login failed" error or stuck on login page

**Solutions**:
1. Disable 2FA on LinkedIn account (automation doesn't support 2FA)
2. Check if LinkedIn is asking for CAPTCHA (log in manually first)
3. Verify credentials in `.env` are correct
4. Try with `HEADLESS_BROWSER=false` to see what's happening

### Issue: Connection Requests Not Sending

**Symptoms**: API returns success but nothing happens

**Solutions**:
1. Check rate limits: `curl http://localhost:8000/auth/status`
2. Verify LinkedIn session is active
3. Check if prospect is already connected
4. Review logs: `docker-compose logs linkedin-service`

### Issue: n8n Workflows Not Executing

**Symptoms**: Scheduled workflows don't run

**Solutions**:
1. Verify workflow is **activated** (toggle in top-right)
2. Check schedule trigger configuration
3. Review execution logs in n8n
4. Ensure n8n can reach linkedin-service: Test with manual execution

### Issue: Database Connection Errors

**Symptoms**: "Database connection failed"

**Solutions**:
1. Check PostgreSQL is running: `docker-compose ps postgres`
2. Verify DATABASE_URL in `.env` matches docker-compose.yml
3. Restart database: `docker-compose restart postgres`
4. Check credentials: `docker-compose exec postgres psql -U linkedin_user -d linkedin_outreach`

### Issue: Services Won't Start

**Symptoms**: Docker containers exit immediately

**Solutions**:
1. Check logs: `docker-compose logs`
2. Verify `.env` file exists and is properly formatted
3. Ensure no port conflicts: `lsof -i :8000,5678,5432`
4. Rebuild containers: `docker-compose up -d --build`

### Issue: Browser Automation Fails

**Symptoms**: Timeout errors or "Element not found"

**Solutions**:
1. LinkedIn may have changed their UI (update selectors in `linkedin.py`)
2. Increase timeout in config
3. Run with `HEADLESS_BROWSER=false` to debug visually
4. Check if LinkedIn is blocking automation (they update detection regularly)

## 🔒 Security Best Practices

1. **Never commit `.env` file** - It's in `.gitignore` for a reason
2. **Use strong passwords** for all credentials
3. **Rotate API keys** regularly
4. **Limit access** to n8n dashboard (use authentication)
5. **Monitor for suspicious activity** in LinkedIn account
6. **Encrypt sensitive data** in database
7. **Use HTTPS** in production (add reverse proxy)

## 📈 Scaling Up

### Run Multiple Campaigns

Create multiple campaigns with different templates and target audiences:

```sql
INSERT INTO campaigns (name, description, status, connection_template_id)
VALUES ('Tech Professionals', 'Targeting CTOs and VPs', 'active', 1);
```

### Add More Workers

For high volume, scale the linkedin-service:

```bash
docker-compose up -d --scale linkedin-service=3
```

### Use Celery for Queue Management

(Advanced - requires additional setup)
- Add Celery worker containers
- Use Redis as message broker
- Queue tasks for distributed processing

## 🎓 Next Steps

1. **Read API Documentation**: http://localhost:8000/docs
2. **Explore n8n Workflows**: See `n8n-workflows/workflow-template-instructions.md`
3. **Join Communities**:
   - n8n Community: https://community.n8n.io
   - LinkedIn Automation Reddit: r/linkedinautomation
4. **Stay Updated**: LinkedIn changes detection methods regularly

## ⚠️ Legal Disclaimer

**This tool is for educational purposes only.**

- Using automation violates [LinkedIn's Terms of Service](https://www.linkedin.com/legal/user-agreement)
- Your account may be suspended or permanently banned
- Ensure compliance with GDPR, CAN-SPAM, and local regulations
- Only use with explicit consent from prospects
- The authors are not responsible for any consequences

**Use at your own risk!**

---

## 📞 Support

For issues and questions:

1. Check this guide thoroughly
2. Review API docs at http://localhost:8000/docs
3. Check logs for error messages
4. Review n8n execution logs
5. Search LinkedIn automation communities

**Good luck with your outreach! 🚀**
