# Creating n8n Workflows - Manual Instructions

Since n8n workflows are best created through the UI, here are step-by-step instructions to build each workflow.

## Workflow 1: Daily Connection Outreach

### Setup Steps:

1. **Create New Workflow** in n8n

2. **Add Schedule Trigger Node**
   - Name: "Daily Schedule"
   - Mode: "Every day"
   - Hour: 9
   - Minute: 0

3. **Add HTTP Request Node** - Get Prospects
   - Name: "Get Prospects to Contact"
   - Method: GET
   - URL: `http://linkedin-service:8000/prospects?is_connected=false&limit=20`
   - Response Format: JSON

4. **Add Split In Batches Node**
   - Name: "Process One at a Time"
   - Batch Size: 1

5. **Add HTTP Request Node** - Send Connection
   - Name: "Send Connection Request"
   - Method: POST
   - URL: `http://linkedin-service:8000/connections/request`
   - Body:
     ```json
     {
       "prospect_id": "={{ $json.id }}",
       "template_id": 1,
       "campaign_id": 1
     }
     ```

6. **Add Wait Node**
   - Name: "Human Delay"
   - Amount: Random between 120-300 seconds

7. **Add Email Node** (optional)
   - Name: "Send Daily Summary"
   - Subject: "LinkedIn Outreach - Daily Summary"
   - Body: Include stats from the day

### Workflow Diagram:
```
[Schedule: 9 AM Daily]
    ↓
[Get Prospects] (HTTP Request)
    ↓
[Split In Batches]
    ↓
[Send Connection] (HTTP Request)
    ↓
[Wait 2-5 mins]
    ↓
[Loop back or Send Summary]
```

---

## Workflow 2: Prospect Import from Google Sheets

### Setup Steps:

1. **Add Google Sheets Trigger**
   - Trigger On: "Row Added"
   - Sheet: Your prospect sheet

2. **Add HTTP Request Node** - Create Prospect
   - Method: POST
   - URL: `http://linkedin-service:8000/prospects`
   - Body:
     ```json
     {
       "linkedin_url": "={{ $json.LinkedIn_URL }}",
       "first_name": "={{ $json.First_Name }}",
       "last_name": "={{ $json.Last_Name }}",
       "company": "={{ $json.Company }}",
       "title": "={{ $json.Title }}"
     }
     ```

3. **Add HTTP Request Node** - Scrape Profile
   - Method: POST
   - URL: `http://linkedin-service:8000/prospects/{{ $json.id }}/scrape`

4. **Add Google Sheets Node** - Update Row
   - Operation: "Update"
   - Update fields with scraped data

### Workflow Diagram:
```
[Google Sheets Trigger: New Row]
    ↓
[Create Prospect in DB]
    ↓
[Scrape LinkedIn Profile]
    ↓
[Update Google Sheet]
```

---

## Workflow 3: Follow-up Message Sequence

### Setup Steps:

1. **Add Webhook Trigger**
   - Path: `/webhook/connection-accepted`

2. **Add Wait Node**
   - Amount: 1 day

3. **Add HTTP Request Node** - Send Welcome Message
   - Method: POST
   - URL: `http://linkedin-service:8000/messages/send`
   - Body:
     ```json
     {
       "prospect_id": "={{ $json.prospect_id }}",
       "content": "Thanks for connecting, {{ $json.first_name }}!..."
     }
     ```

4. **Add Wait Node**
   - Amount: 3 days

5. **Add HTTP Request Node** - Check for Response
   - Method: GET
   - URL: `http://linkedin-service:8000/messages/conversation/{{ $json.prospect_id }}`

6. **Add IF Node**
   - Condition: Check if response_count > 0
   - If YES: End workflow
   - If NO: Continue to follow-up

7. **Add HTTP Request Node** - Send Follow-up
   - Send second message

### Workflow Diagram:
```
[Webhook: Connection Accepted]
    ↓
[Wait 1 Day]
    ↓
[Send Welcome Message]
    ↓
[Wait 3 Days]
    ↓
[Check for Response]
    ↓
[IF No Response]
    ↓
[Send Follow-up]
```

---

## Workflow 4: Response Monitoring & Notification

### Setup Steps:

1. **Add Schedule Trigger**
   - Every 2 hours

2. **Add HTTP Request Node** - Get Inbox
   - Method: GET
   - URL: `http://linkedin-service:8000/messages/inbox?limit=50`

3. **Add Filter Node**
   - Filter for: New messages (unread)

4. **Add Slack/Email Node**
   - Send notification about new responses

5. **Add Postgres Node** (optional)
   - Update response tracking

### Workflow Diagram:
```
[Schedule: Every 2 hours]
    ↓
[Get Inbox Messages]
    ↓
[Filter New Messages]
    ↓
[Send Slack Notification]
    ↓
[Update Database]
```

---

## Advanced: AI-Powered Personalization

### Add OpenAI/Claude Node:

1. **After getting prospect data**
2. **Add AI Node**
   - Prompt:
     ```
     Write a personalized LinkedIn connection request message for:
     Name: {{ $json.full_name }}
     Company: {{ $json.company }}
     Title: {{ $json.title }}

     Make it professional, friendly, and under 300 characters.
     ```

3. **Use AI output** in connection request

---

## Tips for Building Workflows:

1. **Test with Manual Trigger First**: Use manual trigger while building
2. **Use Expression Editor**: Click = to add dynamic expressions
3. **Check Execution Logs**: View detailed logs for each execution
4. **Enable Error Workflow**: Create error handling workflow
5. **Use Sticky Notes**: Document your workflow with notes

## Common n8n Expressions:

```javascript
// Get value from previous node
{{ $json.field_name }}

// Format date
{{ $now.toFormat('yyyy-MM-dd') }}

// Random number
{{ Math.floor(Math.random() * 180) + 120 }}

// Conditional
{{ $json.response_count > 0 ? 'Responded' : 'No Response' }}

// String manipulation
{{ $json.first_name.toLowerCase() }}
```

---

## Connecting to LinkedIn Service API

Always use these base settings for HTTP Request nodes:

- **URL**: `http://linkedin-service:8000` (when inside Docker)
- **URL**: `http://localhost:8000` (when testing outside Docker)
- **Headers**:
  - `Content-Type`: `application/json`
- **Authentication**: None (or implement API key)

---

For visual learners, import these workflows or watch n8n tutorial videos!
