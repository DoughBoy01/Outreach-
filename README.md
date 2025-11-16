# LinkedIn Outreach Automation

A hybrid automation system combining **n8n** workflow orchestration with a **Python microservice** for LinkedIn outreach.

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│         n8n (Workflows)             │
│  - Campaign orchestration           │
│  - Scheduling & triggers            │
│  - Data enrichment                  │
│  - CRM/Sheet integration            │
│  - Analytics & notifications        │
└──────────┬──────────────────────────┘
           │ HTTP API Calls
           │
┌──────────▼──────────────────────────┐
│   Python LinkedIn Service           │
│   (FastAPI Microservice)            │
│  - Connection requests              │
│  - Message sending                  │
│  - Profile scraping                 │
│  - Response monitoring              │
└──────────┬──────────────────────────┘
           │
┌──────────▼──────────────────────────┐
│      PostgreSQL Database            │
│  - Prospects & contacts             │
│  - Campaigns & templates            │
│  - Outreach history                 │
│  - Analytics                        │
└─────────────────────────────────────┘
```

## ✨ Features

### LinkedIn Automation (Python Service)
- ✅ Automated connection requests with personalized notes
- ✅ Multi-step message sequences
- ✅ Profile scraping and data extraction
- ✅ Response monitoring and tracking
- ✅ Anti-detection measures (human-like delays, rate limiting)
- ✅ Session management with cookie persistence

### n8n Workflows
- ✅ Campaign scheduling and management
- ✅ Prospect enrichment pipelines
- ✅ Google Sheets/Airtable integration
- ✅ Email/Slack notifications
- ✅ CRM synchronization
- ✅ A/B testing frameworks
- ✅ Analytics and reporting

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10+
- LinkedIn account (with 2FA disabled for automation)

### Installation

1. **Clone and navigate to repository**
```bash
cd Outreach-
```

2. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your credentials
```

3. **Start services**
```bash
docker-compose up -d
```

4. **Access services**
- n8n Dashboard: http://localhost:5678
- Python API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432

### First Time Setup

1. **Initialize database**
```bash
docker-compose exec linkedin-service python -m app.init_db
```

2. **Create n8n account**
- Navigate to http://localhost:5678
- Create your admin account
- Import workflow templates from `n8n-workflows/`

3. **Configure LinkedIn credentials**
- Use the Python API at http://localhost:8000/docs
- POST to `/auth/login` with your LinkedIn credentials
- Session cookies will be stored securely

## 📊 Usage

### Setting Up a Campaign

1. **Add prospects** (via n8n or API)
   - Import from CSV/Google Sheets
   - Use LinkedIn Sales Navigator exports
   - Manual API calls

2. **Create message templates**
   - Define connection request messages
   - Set up follow-up sequences
   - Use personalization variables: `{first_name}`, `{company}`, `{title}`

3. **Configure campaign in n8n**
   - Import "Connection Outreach" workflow
   - Set schedule (e.g., 20 requests/day at 9 AM)
   - Configure delays and rate limits
   - Add notification preferences

4. **Monitor results**
   - View analytics in n8n dashboard
   - Check database for detailed logs
   - Receive Slack/email alerts for responses

## 📁 Project Structure

```
Outreach-/
├── docker-compose.yml          # All services orchestration
├── .env.example                # Environment variables template
├── README.md                   # This file
│
├── linkedin-service/           # Python microservice
│   ├── app/
│   │   ├── main.py            # FastAPI application
│   │   ├── models.py          # Database models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── database.py        # Database connection
│   │   ├── automation/
│   │   │   ├── linkedin.py    # LinkedIn automation core
│   │   │   ├── session.py     # Session management
│   │   │   └── utils.py       # Helper functions
│   │   └── routers/
│   │       ├── auth.py        # Authentication endpoints
│   │       ├── connections.py # Connection request endpoints
│   │       ├── messages.py    # Messaging endpoints
│   │       └── prospects.py   # Prospect management
│   ├── requirements.txt
│   ├── Dockerfile
│   └── init_db.py
│
├── n8n-workflows/              # Sample workflow templates
│   ├── 01-prospect-enrichment.json
│   ├── 02-connection-outreach.json
│   ├── 03-message-followup.json
│   └── 04-response-monitoring.json
│
└── database/
    └── init.sql                # Database initialization
```

## ⚙️ Configuration

### Environment Variables

```bash
# LinkedIn Credentials (for automation)
LINKEDIN_EMAIL=your-email@example.com
LINKEDIN_PASSWORD=your-secure-password

# Database
DATABASE_URL=postgresql://user:password@postgres:5432/linkedin_outreach

# API Settings
API_SECRET_KEY=your-secret-key-here
API_HOST=0.0.0.0
API_PORT=8000

# n8n Settings
N8N_ENCRYPTION_KEY=your-encryption-key

# Rate Limits (safety)
MAX_CONNECTIONS_PER_DAY=20
MAX_MESSAGES_PER_DAY=50
MIN_DELAY_SECONDS=120
MAX_DELAY_SECONDS=300
```

## 🔒 Security & Compliance

### ⚠️ Important Warnings

1. **LinkedIn Terms of Service**: Automated scraping and outreach violates LinkedIn's ToS
2. **Account Risk**: Your account may be suspended or permanently banned
3. **Legal Compliance**: Ensure GDPR, CAN-SPAM, and local regulations compliance
4. **Ethical Use**: Only for personal/educational purposes with explicit consent

### Safety Features

- ✅ Aggressive rate limiting (configurable)
- ✅ Human-like random delays
- ✅ Session fingerprint rotation
- ✅ Automatic cooldown periods
- ✅ Activity pattern randomization
- ✅ Encrypted credential storage

## 📈 Sample n8n Workflows

### Workflow 1: Daily Connection Outreach
```
Schedule (9 AM daily)
  → Get 20 prospects from DB
  → For each prospect:
      → Generate personalized message (OpenAI/Claude)
      → Call LinkedIn API: Send connection
      → Random delay 2-5 mins
      → Log to database
  → Send summary email
```

### Workflow 2: Follow-up Sequence
```
Webhook (new connection accepted)
  → Wait 24 hours
  → Send welcome message
  → Wait 3 days
  → Check for response
  → If no response: send follow-up
  → Update CRM
```

### Workflow 3: Response Monitor
```
Schedule (every 2 hours)
  → Check LinkedIn inbox
  → For each new message:
      → Extract conversation
      → Classify sentiment (AI)
      → Pause campaign if responded
      → Notify via Slack
      → Update Google Sheet
```

## 🛠️ API Endpoints

### Authentication
- `POST /auth/login` - Authenticate with LinkedIn
- `GET /auth/status` - Check session status
- `POST /auth/logout` - Clear session

### Connections
- `POST /connections/request` - Send connection request
- `GET /connections/pending` - List pending connections
- `GET /connections/accepted` - List accepted connections

### Messages
- `POST /messages/send` - Send message to connection
- `GET /messages/inbox` - Fetch inbox messages
- `GET /messages/conversation/{user_id}` - Get conversation history

### Prospects
- `POST /prospects` - Add new prospect
- `GET /prospects` - List all prospects
- `PUT /prospects/{id}` - Update prospect
- `DELETE /prospects/{id}` - Remove prospect

### Campaigns
- `POST /campaigns` - Create campaign
- `GET /campaigns/{id}/analytics` - Get campaign stats

## 🧪 Testing

```bash
# Run unit tests
docker-compose exec linkedin-service pytest

# Test LinkedIn connection (manual)
curl -X POST http://localhost:8000/connections/request \
  -H "Content-Type: application/json" \
  -d '{"profile_url": "https://linkedin.com/in/johndoe", "message": "Hi John!"}'
```

## 📊 Monitoring & Analytics

- **Database Queries**: Check PostgreSQL for detailed logs
- **n8n Executions**: View workflow execution history in n8n UI
- **API Logs**: Access FastAPI logs via Docker logs

## 🤝 Contributing

This is a personal/educational project. Use responsibly and at your own risk.

## 📄 License

MIT License - Use at your own risk. No warranties provided.

## ⚡ Troubleshooting

### LinkedIn Login Fails
- Ensure 2FA is disabled on your LinkedIn account
- Check if LinkedIn is asking for CAPTCHA (manual intervention needed)
- Verify credentials in .env file

### Connection Requests Not Sending
- Check rate limits in logs
- Verify session is still active (`GET /auth/status`)
- Review LinkedIn connection request limits (20/day recommended)

### n8n Workflows Not Executing
- Check n8n logs: `docker-compose logs n8n`
- Verify webhook URLs are correct
- Ensure Python service is accessible from n8n container

## 📞 Support

For issues, please check:
1. Docker logs: `docker-compose logs`
2. API documentation: http://localhost:8000/docs
3. Database logs for detailed error messages

---

**Disclaimer**: This tool is for educational purposes only. Use at your own risk. The authors are not responsible for any account suspensions, legal issues, or misuse of this software.
