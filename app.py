import os
import base64
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import openai
import smtplib
from email.mime.text import MIMEText

# ─── Load configuration ───────────────────────────────────────────
load_dotenv()   # reads .env
CLIENT_ID     = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("REFRESH_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SENDER_EMAIL  = os.getenv("SENDER_EMAIL")

openai.api_key = OPENAI_API_KEY
app = FastAPI(title="Newsletter Digest GPT", description="AI-powered newsletter digest generator")

# Add CORS middleware for Custom GPT integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://chat.openai.com", "https://chatgpt.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── 1. Gmail service helper ─────────────────────────────────────
def get_gmail_service():
    creds = Credentials(
        token=None,
        refresh_token=REFRESH_TOKEN,
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        token_uri="https://oauth2.googleapis.com/token"
    )
    return build("gmail", "v1", credentials=creds)

# ─── 2. Fetch & summarize ────────────────────────────────────────
def fetch_newsletter_messages():
    svc = get_gmail_service()
    resp = svc.users().messages().list(
        userId="me",
        labelIds=["CATEGORY_NEWSLETTER"],
        q="is:unread"
    ).execute()
    return resp.get("messages", [])

def get_message_body(svc, msg_id):
    msg = svc.users().messages().get(
        userId="me", id=msg_id, format="full"
    ).execute()
    # rudimentary text extraction; you can refine this
    parts = msg["payload"].get("parts", [])
    for p in parts:
        if p["mimeType"] == "text/plain":
            data = p["body"]["data"]
            return base64.urlsafe_b64decode(data).decode("utf-8")
    return ""

def summarize_text(text: str) -> str:
    resp = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{
            "role":"user",
            "content": f"Summarize this newsletter email in two sentences:\n\n{text}"
        }]
    )
    return resp.choices[0].message.content.strip()

def build_digest():
    svc = get_gmail_service()
    msgs = fetch_newsletter_messages()
    sections = []
    for m in msgs:
        body = get_message_body(svc, m["id"])
        if not body:
            continue
        # grab subject header
        full = svc.users().messages().get(userId="me", id=m["id"], format="metadata",
                                          metadataHeaders=["Subject"]).execute()
        subject = next(h["value"] for h in full["payload"]["headers"] if h["name"] == "Subject")
        summary = summarize_text(body)
        sections.append(f"### {subject}\n\n{summary}\n")
    return "\n".join(sections)

# ─── 3. Send via SMTP ─────────────────────────────────────────────
def send_digest(markdown: str):
    msg = MIMEText(markdown, _subtype="markdown")
    msg["Subject"] = "📧 Your Daily Newsletter Digest"
    msg["From"] = SENDER_EMAIL
    msg["To"] = SENDER_EMAIL

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        # If using an App Password, use that here instead of your account password:
        smtp.login(SENDER_EMAIL, os.getenv("EMAIL_PASSWORD"))
        smtp.send_message(msg)

# ─── 4. HTTP endpoints ────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "Newsletter Digest GPT - Fully Connected!",
        "status": "running",
        "features": ["Gmail Integration", "OpenAI Summarization", "Email Delivery"],
        "endpoints": {
            "digest": "/digest - Generate and send newsletter digest",
            "health": "/health - Check configuration status"
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "gmail_configured": bool(REFRESH_TOKEN and CLIENT_ID and CLIENT_SECRET),
        "openai_configured": bool(OPENAI_API_KEY),
        "email_configured": bool(SENDER_EMAIL and os.getenv("EMAIL_PASSWORD"))
    }

@app.get("/digest")
def daily_digest():
    try:
        digest = build_digest()
        if not digest:
            return {"status": "no new newsletters", "message": "No unread newsletter emails found"}
        send_digest(digest)
        return {"status": "digest sent", "message": "Newsletter digest generated and sent successfully!"}
    except Exception as e:
        return {"status": "error", "message": f"Failed to generate digest: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
