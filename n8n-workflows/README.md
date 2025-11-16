# n8n Workflow Templates

This directory contains pre-built n8n workflow templates for LinkedIn outreach automation.

## 📋 Available Workflows

### 1. **Prospect Enrichment** (`01-prospect-enrichment.json`)
- Imports prospects from Google Sheets/CSV
- Enriches profile data via LinkedIn scraping
- Stores in PostgreSQL database

### 2. **Connection Outreach** (`02-connection-outreach.json`)
- Daily scheduled connection requests
- Personalized messages using templates
- Rate limiting and random delays
- Email notifications on completion

### 3. **Message Follow-up** (`03-message-followup.json`)
- Automated follow-up sequences
- Triggers on connection acceptance
- Multi-step drip campaigns
- Response detection

### 4. **Response Monitoring** (`04-response-monitoring.json`)
- Monitors LinkedIn inbox for replies
- Categorizes responses (interested/not interested)
- Pauses campaigns on response
- Slack/email notifications

## 🚀 How to Import Workflows

### Method 1: Via n8n UI

1. Open n8n dashboard at http://localhost:5678
2. Click on **"Workflows"** in the left sidebar
3. Click **"Import from File"** button
4. Select the JSON file from this directory
5. Click **"Import"**
6. Configure credentials and parameters
7. Activate the workflow

### Method 2: Via n8n CLI

```bash
# Copy workflow files to n8n container
docker cp n8n-workflows/ n8n:/home/node/workflows/

# Import via n8n CLI (inside container)
docker exec -it n8n n8n import:workflow --input=/home/node/workflows/01-prospect-enrichment.json
```

## ⚙️ Configuration Required

After importing, you'll need to configure:

### 1. **Credentials**

Create these credentials in n8n:

- **HTTP Request**: For LinkedIn API
  - Base URL: `http://linkedin-service:8000`
  - Authentication: None (or add API key if you implement it)

- **PostgreSQL**: Database connection
  - Host: `postgres`
  - Port: `5432`
  - Database: `linkedin_outreach`
  - User: `${POSTGRES_USER}`
  - Password: `${POSTGRES_PASSWORD}`

- **Google Sheets** (optional): For prospect import
- **Slack** (optional): For notifications
- **Email** (optional): For reports

### 2. **Workflow Parameters**

Each workflow has parameters you can customize:

- **Schedule**: Cron expression for timing
- **Daily Limits**: Max connections/messages per day
- **Delays**: Min/max delay between actions
- **Templates**: Message template IDs
- **Campaign ID**: Which campaign to use

## 📊 Workflow Details

### 01. Prospect Enrichment

**Trigger**: Manual or Google Sheets webhook

**Steps**:
1. Read prospects from Google Sheets
2. For each prospect:
   - Call `/prospects` API to create record
   - Call `/prospects/{id}/scrape` to enrich data
   - Update sheet with enriched data

**Use Case**: Initial prospect import and data enrichment

---

### 02. Connection Outreach

**Trigger**: Schedule (e.g., Daily at 9 AM)

**Steps**:
1. Query database for prospects to contact
2. Limit to N prospects (e.g., 20)
3. For each prospect:
   - Personalize message using template
   - Call `/connections/request` API
   - Random delay 2-5 minutes
   - Log results
4. Send summary email

**Use Case**: Daily automated connection requests

---

### 03. Message Follow-up

**Trigger**: Webhook (from connection accepted event)

**Steps**:
1. Wait 24 hours
2. Send welcome message
3. Wait 3 days
4. Check for response
5. If no response: send follow-up
6. Update CRM/sheets

**Use Case**: Automated message sequences after connection

---

### 04. Response Monitoring

**Trigger**: Schedule (e.g., Every 2 hours)

**Steps**:
1. Call `/messages/inbox` API
2. For each new message:
   - Extract message content
   - Classify response (using AI/keywords)
   - If interested: notify sales team
   - If not interested: mark and stop campaign
   - Update database

**Use Case**: Monitor and categorize incoming responses

## 🔗 Connecting Workflows

You can chain workflows together:

```
Prospect Enrichment → Connection Outreach → Message Follow-up → Response Monitoring
```

Use webhooks between workflows:
- Set up webhook triggers
- Call webhooks from other workflows using HTTP Request nodes

## 🎯 Best Practices

1. **Start Small**: Begin with 5-10 test prospects
2. **Test Workflows**: Run manually before scheduling
3. **Monitor Logs**: Check n8n execution logs regularly
4. **Adjust Delays**: Increase delays if getting rate limited
5. **A/B Test**: Create duplicate workflows with different templates
6. **Track Metrics**: Use analytics workflow to measure performance

## 🛠️ Customization

You can customize workflows by:

- **Adding AI Personalization**: Use OpenAI/Claude nodes to generate custom messages
- **CRM Integration**: Add Salesforce, HubSpot, or Pipedrive nodes
- **Advanced Filtering**: Add logic to filter prospects by criteria
- **Conditional Logic**: Use IF nodes for complex decision trees
- **Error Handling**: Add error notification nodes

## 📈 Sample Metrics Dashboard

Create a workflow to generate daily reports:

```
Schedule (Daily 6 PM)
  ↓
Query Analytics
  ↓
Generate Report
  ↓
Send Email
```

Include metrics:
- Connections sent today
- Acceptance rate
- Messages sent
- Responses received
- Campaign performance

## ⚠️ Important Notes

- **Rate Limits**: Respect LinkedIn's rate limits (20 connections/day)
- **Human-like Behavior**: Use random delays and varied message times
- **Compliance**: Ensure GDPR and legal compliance
- **Testing**: Always test with small batches first
- **Monitoring**: Set up alerts for errors and failures

## 🆘 Troubleshooting

**Workflow Not Executing**:
- Check workflow is activated (toggle in top-right)
- Verify schedule trigger is configured correctly
- Check n8n logs: `docker logs n8n`

**API Connection Errors**:
- Ensure linkedin-service is running: `docker ps`
- Check API is accessible: `http://localhost:8000/health`
- Verify credentials are correct

**Database Connection Failed**:
- Check PostgreSQL is running
- Verify connection string in credentials
- Ensure database is initialized

**No Prospects Being Processed**:
- Check database has prospects: Query `/prospects` API
- Verify workflow filters aren't too restrictive
- Check execution logs for errors

---

For more help, check the main README.md or API documentation at http://localhost:8000/docs
