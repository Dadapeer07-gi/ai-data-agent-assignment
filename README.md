# AI Data Agent — Full Assignment Package

## What is included
- `backend/` : FastAPI backend (with OpenAI integration in `llm_stub.py`)
- `frontend/` : React + Vite frontend (simple upload + chat UI)
- `AI_Data_Agent_Architecture.pdf` : architecture overview

## Setup (Backend)
1. Create and activate a Python virtual environment
   ```bash
   python -m venv .venv
   # mac/linux
   source .venv/bin/activate
   # windows (powershell)
   .\\.venv\\Scripts\\Activate.ps1
   ```

2. Install dependencies
   ```bash
   pip install -r backend/requirements.txt
   ```

3. Set your OpenAI API key (required)
   - mac / linux
     ```bash
     export OPENAI_API_KEY="sk-..."
     ```
   - windows (powershell)
     ```powershell
     setx OPENAI_API_KEY "sk-..."
     # then open a new terminal
     ```

4. Run the backend
   ```bash
   uvicorn app.main:app --reload --port 8000 --app-dir backend/app
   ```

## Setup (Frontend)
1. Install Node.js (LTS) which includes npm
2. From this folder run:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

The frontend dev server runs on http://localhost:5173 and proxies /upload /query to the backend.

## Notes
- If OpenAI key is not set, the backend will fallback to a simple heuristic stub with limited capabilities.
- The backend stores uploaded files in `backend/uploads` and generated charts in `backend/uploads/charts`.
