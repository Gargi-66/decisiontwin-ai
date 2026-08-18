# DecisionTwin AI

DecisionTwin AI is a frontend-first AI decision simulator. Instead of giving a generic recommendation, it creates two plausible paths for a decision and compares their benefits, risks and impact across the user's personal priorities.

## Tech stack
- Frontend: HTML, CSS, JavaScript
- Backend: FastAPI + Pydantic
- AI: Google Gemini API (optional, via `GEMINI_API_KEY`)
- CORS-enabled REST API

## Run locally

### 1. Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="YOUR_KEY_HERE"   # optional but recommended
uvicorn main:app --reload --port 8000
```

### 2. Frontend
In a second terminal:
```bash
cd frontend
python3 -m http.server 5500
```

Open:
http://localhost:5500

If no Gemini key is configured, the project uses a deterministic demo engine so the interface can still be demonstrated. For the hackathon submission, configure Gemini to demonstrate live generative AI.

## Originality / attribution
Built as an original hackathon prototype. Open-source frameworks are used as listed above. Gemini is used as the generative AI service when configured.

## Project structure
- `frontend/` — user interface and interactive decision visualization
- `backend/` — FastAPI API and AI integration
- `docs/` — supporting project documentation
