"""Run with a throwaway database, because the tests delete all rows:
TEST_DATABASE_URL=postgresql://... python -m pytest
"""
import os
import sys
from pathlib import Path

import pytest

if "TEST_DATABASE_URL" not in os.environ:
    pytest.skip("Set TEST_DATABASE_URL to run these tests", allow_module_level=True)

sys.path.insert(0, str(Path(__file__).parents[1] / "app"))
from auth import hash_password  # noqa: E402

PASSWORD = "a-long-test-password"
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
os.environ["APP_PASSWORD_HASH"] = hash_password(PASSWORD)
os.environ["SESSION_SECRET"] = "test-secret"
os.environ.setdefault("GROQ_API_KEY", "fake")
os.environ.setdefault("TAVILY_API_KEY", "fake")

from fastapi.testclient import TestClient  # noqa: E402
from langchain.messages import AIMessage  # noqa: E402
from sqlalchemy import delete  # noqa: E402

import api  # noqa: E402
import auth  # noqa: E402


class FakeAgent:
    def invoke(self, _):
        return {"messages": [AIMessage("# Report")]}


class BrokenAgent:
    def invoke(self, _):
        raise RuntimeError("secret detail")


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "build_agent", FakeAgent)  # free, and the same every time
    auth.failed_logins.clear()
    with TestClient(api.app, base_url="https://testserver") as c:
        with api.Session.begin() as db:
            db.execute(delete(api.Research))
        yield c


@pytest.fixture
def owner(client):
    assert client.post("/api/login", json={"password": PASSWORD}).status_code == 204
    return client


def add_running():
    with api.Session.begin() as db:
        row = api.Research(question="still going")
        db.add(row)
    return row.id


def test_every_private_address_needs_login(client):
    path = f"/api/research/{add_running()}"
    assert client.get("/api/research").status_code == 401
    assert client.post("/api/research", json={"question": "hello"}).status_code == 401
    assert client.get(path).status_code == 401
    assert client.delete(path).status_code == 401


def test_login_cookie_is_protected(client):
    cookie = client.post("/api/login", json={"password": PASSWORD}).headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=strict" in cookie


def test_forged_cookie_is_refused(client):
    client.cookies.set("session", "eyJsb2dnZWRfaW4iOiB0cnVlfQ==.fake.fake")
    assert client.get("/api/research").status_code == 401


def test_five_wrong_passwords_block_login(client):
    for _ in range(5):
        assert client.post("/api/login", json={"password": "wrong"}).status_code == 401
    assert client.post("/api/login", json={"password": PASSWORD}).status_code == 429


def test_logout(owner):
    owner.post("/api/logout")
    assert owner.get("/api/research").status_code == 401


def test_research_is_saved_and_deleted(owner):
    created = owner.post("/api/research", json={"question": "  NVIDIA 2026  "})
    assert created.status_code == 202
    path = f"/api/research/{created.json()['id']}"
    saved = owner.get(path).json()
    assert (saved["question"], saved["status"], saved["report"]) == ("NVIDIA 2026", "done", "# Report")
    assert len(owner.get("/api/research").json()) == 1
    assert owner.delete(path).status_code == 204
    assert owner.get(path).status_code == 404


def test_failure_hides_details(owner, monkeypatch):
    monkeypatch.setattr(api, "build_agent", BrokenAgent)
    created = owner.post("/api/research", json={"question": "hello"}).json()
    response = owner.get(f"/api/research/{created['id']}")
    assert response.json()["status"] == "failed"
    assert "secret detail" not in response.text


def test_only_one_runs_at_a_time(owner):
    running = add_running()
    assert owner.post("/api/research", json={"question": "hello"}).status_code == 409
    assert owner.delete(f"/api/research/{running}").status_code == 409


def test_restart_marks_unfinished_as_failed(owner):
    running = add_running()
    with TestClient(api.app):
        pass
    assert owner.get(f"/api/research/{running}").json()["status"] == "failed"


@pytest.mark.parametrize("question", ["", "    ", "x" * 1001])
def test_bad_questions_are_refused(owner, question):
    assert owner.post("/api/research", json={"question": question}).status_code == 422
