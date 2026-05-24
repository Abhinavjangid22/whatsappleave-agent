# whatsappleave-agent

An industry-style AI automation project that turns WhatsApp leave messages into structured leave records, policy decisions, Google Sheets updates, and automated WhatsApp replies.

## Resume-Ready Description

LeaveFlow-AI is a Flask-based AI automation agent that integrates Twilio WhatsApp, OpenAI, and Google Sheets to process employee leave requests without HR intervention. It extracts leave intent from natural language messages, validates leave policy, stores requests in a spreadsheet, and sends approval or rejection responses automatically.

## Features

- WhatsApp webhook powered by Twilio
- OpenAI-based leave detail extraction
- Rule-based fallback parser for demo reliability
- Leave policy validation and automatic approval logic
- Google Sheets logging for HR operations
- Dashboard-ready JSON parse endpoint
- Analytics and policy endpoints for HR dashboards
- AI chatbot endpoint for leave-policy FAQs
- Voice-note webhook detection with transcription-ready handling
- Multi-language-ready AI extraction pipeline
- Clean modular service architecture
- Logging, validation, and error handling
- Beginner-friendly code with production-minded structure

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| Messaging | Twilio WhatsApp API |
| AI/NLP | OpenAI API |
| Database/Tracking | Google Sheets API |
| Config | python-dotenv |
| Deployment | Render, Railway, Heroku, or any WSGI host |

## System Architecture

```text
Employee WhatsApp Message
        |
        v
Twilio WhatsApp Sandbox/API
        |
        v
Flask /webhook Endpoint
        |
        +--> Leave Parser
        |       +--> OpenAI Structured JSON Extraction
        |       +--> Rule-Based Fallback Parser
        |
        +--> Policy Checker
        |
        +--> Google Sheets Logger
        |
        v
Automated WhatsApp Response
```

## Project Structure

```text
LeaveFlow-AI/
├── app.py
├── requirements.txt
├── .env
├── .env.example
├── README.md
├── .gitignore
├── services/
│   ├── __init__.py
│   ├── whatsapp.py
│   ├── leave_parser.py
│   ├── google_sheet.py
│   ├── policy_checker.py
│   └── ai_engine.py
├── utils/
│   ├── __init__.py
│   └── helpers.py
├── templates/
└── static/
```

## How It Works

1. Employee sends a WhatsApp message such as `I need sick leave tomorrow due to fever`.
2. Twilio forwards the message to the Flask `/webhook` route.
3. LeaveFlow-AI extracts employee name, leave type, dates, and reason.
4. The policy checker validates requested days against leave balances.
5. The request is appended to Google Sheets.
6. The employee receives an automated WhatsApp response.

## Sample Supported Messages

```text
I need sick leave tomorrow due to fever
Casual leave for 2 days because of family work
I want annual leave next Monday
Please apply sick leave from 2026-06-01 to 2026-06-03 due to medical tests
```

## Sample API Response

POST `/api/parse`

```json
{
  "message": "I need sick leave tomorrow due to fever"
}
```

Response:

```json
{
  "parsed_leave": {
    "employee_name": "Unknown Employee",
    "leave_type": "sick",
    "start_date": "2026-05-25",
    "end_date": "2026-05-25",
    "reason": "fever",
    "raw_message": "I need sick leave tomorrow due to fever",
    "confidence": 0.72,
    "language": "unknown"
  },
  "policy": {
    "status": "Approved",
    "message": "Your sick leave is approved for 1 day(s).",
    "requested_days": 1,
    "available_balance": 6
  }
}
```

## Installation

```bash
git clone <your-repo-url>
cd LeaveFlow-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux:

```bash
source venv/bin/activate
```

## Environment Variables

Create a `.env` file from `.env.example`:

```env
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=whatsapp:+14155238886
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
GOOGLE_SHEET_NAME=LeaveFlow-AI Requests
GOOGLE_CREDENTIALS_FILE=google_credentials.json
ENABLE_GOOGLE_SHEETS=false
LOG_LEVEL=INFO
```

Set `ENABLE_GOOGLE_SHEETS=true` only after adding your Google service account credentials file.

## Google Sheets Setup

1. Create a Google Cloud project.
2. Enable the Google Sheets API and Google Drive API.
3. Create a service account and download the JSON key.
4. Save it as `google_credentials.json` in the project root.
5. Create a spreadsheet named `LeaveFlow-AI Requests`.
6. Share the spreadsheet with the service account email.
7. Set `ENABLE_GOOGLE_SHEETS=true`.

## Twilio WhatsApp Setup

1. Create a Twilio account.
2. Open the WhatsApp Sandbox or configure an approved WhatsApp sender.
3. Set the webhook URL to:

```text
https://your-domain.com/webhook
```

For local testing, expose Flask with ngrok:

```bash
flask --app app run --port 5000
ngrok http 5000
```

Use the generated HTTPS URL as the Twilio webhook.

## Running Locally

```bash
flask --app app run --debug
```

Health check:

```bash
curl http://127.0.0.1:5000/
```

Parser test:

```bash
curl -X POST http://127.0.0.1:5000/api/parse \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"I need sick leave tomorrow due to fever\"}"
```

## Deployment

### Render

1. Push this project to GitHub.
2. Create a new Web Service on Render.
3. Add environment variables from `.env.example`.
4. Use this start command:

```bash
gunicorn app:app
```

### Railway or Heroku

Use the same environment variables and start command:

```bash
gunicorn app:app
```

## Screenshots

Add screenshots here after connecting Twilio and Google Sheets:

- WhatsApp request and automated response
- Google Sheets leave log
- API parse response
- Deployment dashboard

## API Workflow

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/` | GET | Health check |
| `/webhook` | POST | Twilio WhatsApp webhook |
| `/api/parse` | POST | Test leave parsing and policy checks |
| `/api/policies` | GET | Return configured leave balances |
| `/api/analytics` | GET | Return dashboard-ready automation metadata |
| `/api/chat` | POST | Ask AI leave-policy questions |

## Leave Policy Defaults

| Leave Type | Balance |
| --- | ---: |
| Sick | 6 days |
| Casual | 8 days |
| Annual | 18 days |
| Maternity | 180 days |
| Paternity | 15 days |
| Unpaid | 365 days |

## Bonus Feature Roadmap

- Voice note transcription using speech-to-text
- Employee leave balance lookup from HRMS
- Multi-language intent detection and translation
- HR dashboard with leave analytics
- Slack or email escalation for rejected requests
- AI chatbot for leave policy FAQs
- Authentication for dashboard APIs
- Monthly leave reports and charts

## Why This Project Stands Out

LeaveFlow-AI is more than a CRUD app. It demonstrates real business automation, AI extraction, API integration, webhook handling, policy logic, and operational logging. It is suitable for AI/ML portfolios, internship applications, resume projects, and GitHub showcases.
