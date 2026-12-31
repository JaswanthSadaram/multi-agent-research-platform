import logging
import os
import uuid
from contextlib import asynccontextmanager
from datetime import datetime

from dotenv import load_dotenv
from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from starlette.middleware.sessions import SessionMiddleware

from auth import check_password, require_login
from db import Base, Research, Session, engine
from llm import build_agent

load_dotenv()
log = logging.getLogger("uvicorn.error")


class LoginIn(BaseModel):
    password: str = Field(max_length=200)


class ResearchIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=3, max_length=1000)


class ResearchItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    question: str
    status: str
    created_at: datetime


class ResearchDetail(ResearchItem):
    report: str | None


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    # Anything still "running" was cut off when the server last stopped.
    with Session.begin() as db:
        db.execute(update(Research).where(
            Research.status == "running").values(status="failed"))
    yield


def run_research(research_id: uuid.UUID, question: str) -> None:
    """Runs after the response is sent. The page checks the status until it is finished."""
    try:
        result = build_agent().invoke(
            {"messages": [{"role": "user", "content": question}]})
        report = result["messages"][-1].text.strip()
        status = "done" if report else "failed"
    except Exception:
        log.exception("Research %s failed", research_id)  # details stay on the server
        report, status = None, "failed"

    with Session.begin() as db:
        db.execute(update(Research).where(Research.id == research_id)
                   .values(report=report, status=status))


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    max_age=30 * 24 * 60 * 60,
    same_site="strict",  # other websites cannot use your login
    https_only=True,     # browsers also allow this on http://localhost
)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/login", status_code=204)
def login(body: LoginIn, request: Request):
    check_password(body.password)
    request.session["logged_in"] = True


@app.post("/api/logout", status_code=204)
def logout(request: Request):
    request.session.clear()


# Every address below needs a login.
private = APIRouter(prefix="/api/research", dependencies=[Depends(require_login)])


@private.get("", response_model=list[ResearchItem])
def list_research():
    with Session() as db:
        return db.scalars(
            select(Research).order_by(Research.created_at.desc()).limit(100)).all()


@private.post("", response_model=ResearchDetail, status_code=202)
def start_research(body: ResearchIn, background: BackgroundTasks):
    row = Research(question=body.question)
    try:
        with Session.begin() as db:
            db.add(row)
    except IntegrityError:
        raise HTTPException(409, "Another research is still running. Wait for it to finish.")
    background.add_task(run_research, row.id, row.question)
    return row


@private.get("/{research_id}", response_model=ResearchDetail)
def get_research(research_id: uuid.UUID):
    with Session() as db:
        row = db.get(Research, research_id)
    if not row:
        raise HTTPException(404, "Research not found.")
    return row


@private.delete("/{research_id}", status_code=204)
def delete_research(research_id: uuid.UUID):
    with Session.begin() as db:
        row = db.get(Research, research_id)
        if not row:
            raise HTTPException(404, "Research not found.")
        if row.status == "running":
            raise HTTPException(409, "Wait for this research to finish first.")
        db.delete(row)


app.include_router(private)
