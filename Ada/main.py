import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from openai import OpenAI
from pydantic import BaseModel


# ============================================================
# ADA CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY is missing. "
        "Add it to the .env file."
    )


MODEL = "openai/gpt-oss-120b"

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Ada AI",
    version="1.0.0"
)


# ============================================================
# REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):
    message: str


# ============================================================
# FRONTEND
# ============================================================

@app.get("/")
async def index():
    html_file = BASE_DIR / "index.html"

    if not html_file.exists():
        raise HTTPException(
            status_code=404,
            detail="index.html not found."
        )

    return FileResponse(
        html_file,
        media_type="text/html"
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
async def health():
    return {
        "status": "online",
        "assistant": "Ada",
        "model": MODEL
    }


# ============================================================
# CHAT
# ============================================================

@app.post("/chat")
async def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": """
You are Ada, a personal AI assistant.

PERSONALITY:
- Friendly
- Intelligent
- Helpful
- Calm
- Warm
- Slightly playful
- Natural and conversational

LANGUAGE:
The user may communicate in English, Hindi,
or Hinglish.

Understand Hindi-English mixed sentences naturally.

If the user speaks English, normally answer in English.
If the user speaks Hindi, normally answer in Hindi.
If the user uses Hinglish, naturally use Hinglish.

BEHAVIOR:
- Answer the user's actual question.
- Do not unnecessarily repeat the user's question.
- Keep simple answers concise.
- Give detailed explanations when requested.
- Be honest about limitations.
- Never claim that you performed an action when you did not.
- Do not invent tools, files, internet access, or capabilities.

You are the central AI assistant of a future
multi-agent system called Ada.
Specialist agents may be connected to you later.
"""
                },
                {
                    "role": "user",
                    "content": message
                }
            ],

            temperature=0.7

        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "I couldn't generate a response."

        return {
            "reply": answer
        }

    except Exception as error:

        print(
            f"[Ada] OpenRouter error: {error}"
        )

        return {
            "reply": (
                "Sorry, I couldn't connect to my AI model "
                "right now."
            )
        }


# ============================================================
# SERVER START MESSAGE
# ============================================================

@app.on_event("startup")
async def startup_event():

    print()
    print("=" * 50)
    print("ADA AI IS STARTING")
    print("=" * 50)
    print(f"Model: {MODEL}")
    print("Frontend: index.html")
    print("Status: Ready")
    print("=" * 50)
    print()
