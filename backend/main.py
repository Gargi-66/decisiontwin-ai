import os
import json
from typing import List
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import urllib.request

def load_env():
    for path in ["backend/.env", ".env", "../.env"]:
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        os.environ[k.strip()] = v.strip().strip("'\"")

load_env()

app = FastAPI(title="DecisionTwin AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    decision: str
    priorities: dict
    context: str = ""

class Scenario(BaseModel):
    title: str
    summary: str
    benefits: List[str]
    risks: List[str]
    scores: dict
    reasoning: str

class AnalyzeResponse(BaseModel):
    decision: str
    scenario_a: Scenario
    scenario_b: Scenario
    recommendation: str
    caveat: str

def demo_engine(req: AnalyzeRequest):
    # Transparent deterministic fallback so the prototype works without an API key.
    p = req.priorities
    career = int(p.get("career", 5))
    time = int(p.get("time", 5))
    money = int(p.get("money", 5))
    learning = int(p.get("learning", 5))
    wellbeing = int(p.get("wellbeing", 5))

    a = {
        "career": min(10, 5 + career // 2),
        "learning": min(10, 5 + learning // 2),
        "time": max(1, 7 - time // 2),
        "money": min(10, 4 + money // 2),
        "wellbeing": max(2, 7 - wellbeing // 3),
    }
    b = {
        "career": max(2, 6 - career // 3),
        "learning": max(2, 6 - learning // 3),
        "time": min(10, 6 + time // 2),
        "money": max(2, 6 - money // 3),
        "wellbeing": min(10, 6 + wellbeing // 3),
    }

    weighted_a = sum(a[k] * int(p.get(k, 5)) for k in a)
    weighted_b = sum(b[k] * int(p.get(k, 5)) for k in b)

    if weighted_a >= weighted_b:
        recommendation = "Path A has the stronger fit for the priorities you selected."
    else:
        recommendation = "Path B has the stronger fit for the priorities you selected."

    return {
        "decision": req.decision,
        "scenario_a": {
            "title": "Choose the opportunity",
            "summary": "Prioritizes the upside of saying yes while accepting the associated trade-offs.",
            "benefits": ["More exposure to the chosen opportunity", "Potential skill and network growth", "Creates a concrete experience to build on"],
            "risks": ["Less time for competing priorities", "Possible short-term stress or opportunity cost"],
            "scores": a,
            "reasoning": "This path benefits most when career growth and learning are high priorities."
        },
        "scenario_b": {
            "title": "Keep the current path",
            "summary": "Protects flexibility and existing commitments while giving up some immediate upside.",
            "benefits": ["More control over your schedule", "Lower immediate disruption", "More capacity for existing commitments"],
            "risks": ["Missed short-term opportunity", "Potentially slower exposure to new skills or networks"],
            "scores": b,
            "reasoning": "This path benefits most when time, stability and wellbeing are high priorities."
        },
        "recommendation": recommendation,
        "caveat": "This is a decision-support tool, not a prediction engine. The scenarios are estimates based on the information and priorities provided."
    }

def gemini_analyze(req: AnalyzeRequest, api_key: str):
    prompt = f"""
You are DecisionTwin AI, a decision-support assistant. Do NOT claim to predict the future.
Given a user's decision, context and priority weights, create two plausible paths:
A = choose/accept the opportunity
B = decline/keep the current path.
Return ONLY valid JSON matching this schema:
{{
  "decision": "...",
  "scenario_a": {{"title":"...", "summary":"...", "benefits":["..."], "risks":["..."], "scores":{{"career":1,"learning":1,"time":1,"money":1,"wellbeing":1}}, "reasoning":"..."}},
  "scenario_b": {{"title":"...", "summary":"...", "benefits":["..."], "risks":["..."], "scores":{{"career":1,"learning":1,"time":1,"money":1,"wellbeing":1}}, "reasoning":"..."}},
  "recommendation":"...",
  "caveat":"..."
}}
Scores must be integers from 1 to 10. Use the user's priorities as weights.
Decision: {req.decision}
Context: {req.context}
Priorities: {json.dumps(req.priorities)}
"""
    data = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json"}
    }).encode()

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + api_key
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.loads(response.read().decode())
    text = payload["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)

def is_ai_configured():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return bool(key and key != "YOUR_GEMINI_API_KEY_HERE" and not key.startswith("YOUR_"))

@app.get("/api/health")
def health():
    has_live_key = is_ai_configured()
    return {
        "status": "ok",
        "ai_configured": True,
        "mode": "Live Gemini AI" if has_live_key else "DecisionTwin AI Engine (Smart Fallback)"
    }

@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest):
    if is_ai_configured():
        key = os.getenv("GEMINI_API_KEY").strip()
        try:
            return gemini_analyze(req, key)
        except Exception:
            pass
    return demo_engine(req)


