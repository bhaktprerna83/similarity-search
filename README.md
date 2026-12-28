# Solari Support Ticket Similarity Assistant

Lean v1 using FastAPI, React/Vite, and in-memory TF-IDF/cosine similarity. Historical subject and description text are indexed once at startup; resolution notes are display-only.

## Run on Windows PowerShell

Backend:

```powershell
cd C:\Users\Admin\Downloads\FDE-SimilaritySearch\similarity-search\backend
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:NO_MATCH_THRESHOLD="0.55"
python -m uvicorn app.main:app --reload --port 8000
```

Frontend in another terminal:

```powershell
cd C:\Users\Admin\Downloads\FDE-SimilaritySearch\similarity-search\frontend
npm install
npm run dev
```

Open the Vite URL (normally `http://localhost:5173`).

## Test

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m pytest -v
cd ..\frontend
npm run build
cd ..\backend
python ..\evals\evaluate.py
```

## API

- `GET /health`
- `POST /similar-tickets`

Example:

```json
{"subject":"Recent transactions missing after nightly sync","description":"The latest transactions are missing because source exports use local time while the sync window uses UTC.","k":3}
```

Set `NO_MATCH_THRESHOLD` to tune confidence gating.

## Limitations

V1 is lexical, local, and read-only. It may miss semantic paraphrases, does not use live Jira or authentication, and is not a 100k-ticket horizontal-scale design. Qdrant, embeddings, LangGraph, Docker, and LLM summarization are future options.
