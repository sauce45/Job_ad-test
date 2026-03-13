# Tesco Career Coach MVP

A chat-based career coach that helps people discover Tesco roles matching their skills, interests, and career goals. Built from real Tesco job advert data.

## How It Works

1. **Data pipeline** ingests 29K+ Tesco job adverts from XLS, filters non-English content, deduplicates to ~7,800 unique role archetypes
2. **Enrichment** extracts skills, classifies role families, computes work-style dimensions, and pre-computes adjacent roles
3. **Guided chat** asks 6 short questions with quick-select options to build a user profile
4. **Recommender** matches the profile against enriched roles using transparent dimension similarity + skill overlap scoring
5. **Results** show best-fit roles, adjacent options, future paths, and career ladders — all with clear explanations

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+

### 1. Run the data pipeline

```bash
pip install openpyxl
python src/pipeline.py
python src/enricher.py
```

This produces `data/processed/roles_enriched.json` (~7,800 enriched role archetypes).

### 2. Start the backend

```bash
pip install fastapi uvicorn
python -m uvicorn src.api:app --reload --port 8000
```

API endpoints:
- `GET /chat/start` — start a new chat session
- `POST /chat/answer` — submit an answer, get next question
- `GET /chat/result/{session_id}` — get recommendations
- `GET /roles/{role_id}` — get role details
- `GET /career-paths/{family}` — get career path for a role family

### 3. Start the frontend

```bash
cd app
npm install
npm run dev
```

Open http://localhost:5173

### 4. Run tests

```bash
python tests/test_personas.py
```

## Project Structure

```
data/raw/                    # Source XLS
data/processed/              # Pipeline outputs (enriched JSON)
docs/                        # Data assessment, model docs, chat flow, matching logic
schemas/                     # JSON schemas for role, user profile
src/
  pipeline.py                # Ingest, clean, deduplicate
  enricher.py                # Classify, extract skills, compute dimensions
  role_store.py              # Load and query enriched roles
  chat_engine.py             # Guided 6-question chat flow
  recommender.py             # Scoring, matching, explanation
  api.py                     # FastAPI backend
app/                         # React + Vite frontend
tests/test_personas.py       # 5 test personas
```

## Data Source

`UK46081237_open_2026-03-12.xlsx` — 29,440 Tesco job adverts with 8,873 unique titles across Retail, Cafe, Logistics, Tech, Corporate, Finance, HR, Marketing, Operations, and Pharmacy.

## Known Limitations

- **Deterministic enrichment**: Skills and dimensions are extracted via keyword matching, not LLM. Quality is good for common roles but may miss nuance for niche roles.
- **Career paths are illustrative**: Defined per role family as typical progressions, not derived from actual employee data.
- **No location filtering**: The source data has no structured location field.
- **Session state is in-memory**: Sessions are lost on server restart (acceptable for MVP demo).
- **No free-text input**: Chat is entirely predefined options — no open-ended questions yet.
