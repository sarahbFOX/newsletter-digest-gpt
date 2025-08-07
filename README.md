# Newsletter Digest GPT

AI-powered newsletter digest generator using Gmail and OpenAI.

## Features

- 📧 Fetches unread newsletter emails from Gmail
- 🤖 Generates AI summaries using OpenAI GPT
- 📨 Sends beautiful digest emails
- 🚀 FastAPI backend ready for Custom GPT integration

## Quick Deploy

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/template/your-template-id)

## Manual Setup

1. Clone this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables (see `.env.example`)
4. Run: `uvicorn app:app --reload`

## Environment Variables

```bash
CLIENT_ID=your_gmail_client_id
CLIENT_SECRET=your_gmail_client_secret
REFRESH_TOKEN=your_gmail_refresh_token
OPENAI_API_KEY=your_openai_api_key
SENDER_EMAIL=your_email@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
```

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Check configuration status
- `GET /digest` - Generate and send newsletter digest
- `GET /docs` - Interactive API documentation

## Custom GPT Integration

Once deployed, use the OpenAPI schema to create a Custom GPT with Actions:

1. Copy your Railway deployment URL
2. Go to ChatGPT → Create a GPT
3. Add Actions using the provided OpenAPI schema
4. Point to your deployed API endpoints

## Usage

Call the `/digest` endpoint to:
1. Fetch unread newsletter emails from Gmail
2. Generate AI summaries for each newsletter
3. Send a consolidated digest email

Perfect for daily automation or Custom GPT integration!