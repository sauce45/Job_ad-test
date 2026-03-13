"""
FastAPI backend for Tesco Career Coach MVP.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.chat_engine import ChatSession
from src.role_store import get_store
from src.recommender import recommend, get_career_paths

app = FastAPI(title="Tesco Career Coach MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session store (MVP — no persistence needed)
sessions: dict[str, ChatSession] = {}


class AnswerRequest(BaseModel):
    session_id: str
    question_id: str
    value: str


class StartResponse(BaseModel):
    session_id: str
    question: dict


class AnswerResponse(BaseModel):
    session_id: str
    question: dict | None
    is_complete: bool


class ResultsResponse(BaseModel):
    session_id: str
    profile: dict
    recommendations: list[dict]
    career_paths: list[dict]


@app.get("/chat/start")
def chat_start() -> StartResponse:
    """Start a new chat session."""
    session = ChatSession()
    sessions[session.session_id] = session
    question = session.get_current_question()
    return StartResponse(session_id=session.session_id, question=question)


@app.post("/chat/answer")
def chat_answer(req: AnswerRequest) -> AnswerResponse:
    """Submit an answer and get the next question."""
    session = sessions.get(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    next_q = session.answer(req.question_id, req.value)
    return AnswerResponse(
        session_id=req.session_id,
        question=next_q,
        is_complete=session.is_complete(),
    )


@app.get("/chat/result/{session_id}")
def chat_result(session_id: str) -> ResultsResponse:
    """Get recommendations for a completed session."""
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.is_complete():
        raise HTTPException(status_code=400, detail="Chat not complete yet")

    profile = session.get_profile()
    store = get_store()
    recs = recommend(profile, store)

    # Collect career paths for recommended role families
    families_seen = set()
    paths = []
    for rec in recs:
        fam = rec["role_family"]
        if fam not in families_seen:
            families_seen.add(fam)
            path = get_career_paths(fam)
            if path:
                paths.append({"family": fam, **path})

    return ResultsResponse(
        session_id=session_id,
        profile=profile.to_dict(),
        recommendations=recs,
        career_paths=paths[:3],
    )


@app.get("/roles/{role_id}")
def get_role(role_id: str):
    """Get details for a specific role."""
    store = get_store()
    role = store.get(role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    # Include adjacent role details
    adjacent_details = []
    for adj_id in role.get("adjacent_role_ids", [])[:5]:
        adj = store.get(adj_id)
        if adj:
            adjacent_details.append({
                "role_id": adj["role_id"],
                "normalized_title": adj["normalized_title"],
                "role_family": adj["role_family"],
                "seniority": adj["seniority"],
            })

    return {**role, "adjacent_roles": adjacent_details}


@app.get("/career-paths/{family}")
def career_path(family: str):
    """Get career path for a role family."""
    path = get_career_paths(family)
    if not path:
        raise HTTPException(status_code=404, detail="Career path not found")
    return {"family": family, **path}
