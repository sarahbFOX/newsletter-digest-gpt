from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Newsletter Digest GPT",
    description="AI-powered newsletter digest generator using Gmail and OpenAI",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class DigestRequest(BaseModel):
    email_count: int = 10
    summary_type: str = "brief"  # brief, detailed, bullet_points

class DigestResponse(BaseModel):
    digest: str
    email_count: int
    timestamp: str

@app.get("/")
async def root():
    return {
        "message": "Welcome to Newsletter Digest GPT!",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "generate_digest": "/digest",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "gmail_configured": bool(os.getenv("GMAIL_REFRESH_TOKEN")),
        "openai_configured": bool(os.getenv("OPENAI_API_KEY"))
    }

@app.post("/digest", response_model=DigestResponse)
async def generate_digest(request: DigestRequest):
    """
    Generate a digest from recent newsletter emails
    """
    try:
        # TODO: Implement Gmail service to fetch emails
        # TODO: Implement OpenAI service to generate digest
        
        # For now, return a placeholder response
        from datetime import datetime
        return DigestResponse(
            digest="📧 Newsletter Digest Coming Soon!\n\nThis endpoint will soon fetch your recent newsletter emails and generate an AI-powered digest using OpenAI GPT.",
            email_count=0,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test-gmail")
async def test_gmail_connection():
    """Test Gmail API connection"""
    # TODO: Implement Gmail connection test
    return {"message": "Gmail connection test - coming soon!"}

@app.get("/test-openai")
async def test_openai_connection():
    """Test OpenAI API connection"""
    # TODO: Implement OpenAI connection test
    return {"message": "OpenAI connection test - coming soon!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)