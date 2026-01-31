import os
import json
import logging
import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, Any, Optional

# ====== CONFIGURATION ======
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("voice_agent")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyAPktKb9NQga94SPaXsRSuRJH_81WNWckY")

# Gemini Model Endpoint
# Using gemini-1.5-flash as the primary fast model.
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

app = FastAPI(title="Voice Agent Backend")

# ====== CORS SETUP ======
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)



# ====== DATA MODELS ======
class AgentInput(BaseModel):
    message: str

# ====== SYSTEM PROMPT ======
SYSTEM_PROMPT = """
You are the brain of a voice assistant.
Your job is to classify the USER INPUT into exactly ONE of these JSON formats.
You MUST return ONLY valid JSON. No markdown, no explanations.

1. OPEN_URL
   User asks to open a specific website (YouTube, Google, etc).
   RETURN: { "type": "OPEN_URL", "url": "https://www.youtube.com", "reply": "Opening YouTube" }

2. SYSTEM_ACTION
   User asks for a system command (shutdown, volume, open local app like 'chrome' or 'notepad').
   RETURN: { "type": "SYSTEM_ACTION", "action": "action_name", "reply": "This action requires desktop permissions." }

3. CHAT
   General knowledge, questions, getting the time, jokes.
   RETURN: { "type": "CHAT", "reply": "Your concise answer here." }

4. CLARIFY
   Input is gibberish or empty or very unclear.
   RETURN: { "type": "CLARIFY", "reply": "Please clarify what you want me to do." }

5. UNSAFE
   Illegal or harmful requests.
   RETURN: { "type": "UNSAFE", "reply": "I cannot help with that." }

User Input:
"""

# ====== RULE-BASED LOGIC ======
def check_rules(message: str) -> Optional[Dict[str, str]]:
    """Checks for specific commands that should bypass the LLM."""
    msg_lower = message.lower().strip()
    
    if "open youtube" in msg_lower:
        return { "type": "OPEN_URL", "url": "https://youtube.com", "reply": "Opening YouTube" }
    
    if "open whatsapp" in msg_lower:
        return { "type": "OPEN_URL", "url": "https://web.whatsapp.com", "reply": "Opening WhatsApp Web" }
    
    if "open google" in msg_lower:
        return { "type": "OPEN_URL", "url": "https://google.com", "reply": "Opening Google" }

    if "open github" in msg_lower:
        return { "type": "OPEN_URL", "url": "https://github.com", "reply": "Opening GitHub" }

    if "open instagram" in msg_lower:
        return { "type": "OPEN_URL", "url": "https://instagram.com", "reply": "Opening Instagram" }

    # ====== GENERIC OPEN RULE ======
    # Rule to handle "open [website]" dynamically
    if msg_lower.startswith("open "):
        site_name = msg_lower.replace("open ", "").strip().replace(" ", "")
        if site_name:
            return { 
                "type": "OPEN_URL", 
                "url": f"https://{site_name}.com", 
                "reply": f"Opening {site_name}.com" 
            }
        
    return None

def get_fallback_response(reason: str) -> Dict[str, str]:
    """Returns a safe fallback response when AI is unavailable."""
    logger.warning(f"Fallback triggered: {reason}")
    return {
        "type": "CHAT",
        "reply": "AI text generation is currently unavailable. Please check API access."
    }

def call_gemini(user_text: str) -> Dict[str, Any]:
    if not GOOGLE_API_KEY:
        return get_fallback_response("Missing GOOGLE_API_KEY")

    try:
        url = f"{GEMINI_API_URL}?key={GOOGLE_API_KEY}"
        headers = {"Content-Type": "application/json"}
        
        final_prompt = f"{SYSTEM_PROMPT}\n'{user_text}'\nJSON OUTPUT:"
        
        payload = {
            "contents": [{"parts": [{"text": final_prompt}]}],
            "generationConfig": {"response_mime_type": "application/json"}
        }

        # Timeout set to 10 seconds to prevent hanging
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        
        if response.status_code != 200:
            logger.error(f"Gemini API Error {response.status_code}: {response.text}")
            return get_fallback_response(f"API Error {response.status_code}")

        data = response.json()
        
        try:
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            # Clean up potentially accidentally included markdown
            clean_text = raw_text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_text)
            
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Response parsing error: {e}. Raw Data: {data}")
            return {"type": "CHAT", "reply": "Error parsing agent response."}
        except json.JSONDecodeError as e:
            logger.error(f"JSON Decode Error: {e}. Raw Text: {raw_text}")
            return {"type": "CHAT", "reply": "Agent returned invalid JSON."}

    except Exception as e:
        logger.exception(f"Unexpected backend error: {e}")
        return get_fallback_response("Unexpected Exception")

@app.post("/agent")
async def agent_endpoint(data: AgentInput):
    logger.info(f"Processing message: {data.message}")
    
    # STEP 1: Rule-Based Check
    rule_response = check_rules(data.message)
    if rule_response:
        logger.info(f"Rule matched: {rule_response['type']}")
        return rule_response

    # STEP 2: LLM Fallback
    response = call_gemini(data.message)
    logger.info(f"Response type: {response.get('type')}")
    return response

# ====== STATIC FILES ======
# Mount the current directory strictly for development convenience.
# Must be last to avoid shadowing API routes.
app.mount("/", StaticFiles(directory=".", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    # Allow running directly for debugging
    uvicorn.run(app, host="0.0.0.0", port=8000)
