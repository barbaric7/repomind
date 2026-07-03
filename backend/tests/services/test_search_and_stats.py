"""Tests for SearchService and StatisticsService (Phase 4 + 5),
plus API-level tests using the FastAPI test client (Phase 12)."""

import textwrap

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import github_service
from app.services.analysis_service import AnalysisService

client = TestClient(app, raise_server_exceptions=False)


@pytest.fixture()
def fake_repo(tmp_path, monkeypatch):
    """Creates a small Python repo and points REPOS_DIR at it."""

    repo = tmp_path / "demo"
    repo.mkdir()

    (repo / "models.py").write_text(
        textwrap.dedent(
            '''
            """Data models."""

            class Person:
                """Base person."""
                def __init__(self, name):
                    self.name = name

            class User(Person):
                def greet(self):
                    return say_hello(self.name)

            def say_hello(name):
                """Greets someone."""
                return f"Hello {name}"
            '''
        ),
        encoding="utf-8",
    )

    (repo / "app.py").write_text(
        textwrap.dedent(
            """
            from models import User

            def main():
                user = User("amit")
                user.greet()
            """
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(github_service, "REPOS_DIR", tmp_path)
    AnalysisService.invalidate("demo")

    yield "demo"

    AnalysisService.invalidate("demo")


def test_search_function(fake_repo):
    response = client.get(f"/github/search/{fake_repo}?q=say_hello")

    assert response.status_code == 200
    data = response.json()

    assert data["total"] >= 1
    top = data["results"][0]
    assert top["type"] == "function"
    assert top["name"] == "say_hello"
    assert top["file"] == "models.py"
    assert top["line"] > 0


def test_search_type_filter(fake_repo):
    response = client.get(f"/github/search/{fake_repo}?q=&type=class")

    assert response.status_code == 200
    names = {r["name"] for r in response.json()["results"]}
    assert {"Person", "User"} <= names


def test_statistics(fake_repo):
    response = client.get(f"/github/statistics/{fake_repo}")

    assert response.status_code == 200
    data = response.json()

    assert data["language"] == "Python"
    assert data["metrics"]["files"] == 2
    assert data["metrics"]["classes"] == 2
    assert data["metrics"]["inheritance"] >= 1
    assert data["metrics"]["lines_of_code"] > 0
    assert "node_distribution" in data["charts"]


def test_summary(fake_repo):
    response = client.get(f"/github/analyze/{fake_repo}")

    assert response.status_code == 200
    data = response.json()

    assert data["supported"] is True
    assert data["functions"] >= 3


def test_symbol_details(fake_repo):
    response = client.get(f"/github/symbol/{fake_repo}/say_hello")

    assert response.status_code == 200
    data = response.json()

    assert data["definitions"][0]["kind"] == "function"
    assert data["definitions"][0]["docstring"] == "Greets someone."
    assert any(ref["caller"] == "greet" for ref in data["references"])


def test_symbol_not_found(fake_repo):
    response = client.get(f"/github/symbol/{fake_repo}/nope_xyz")

    assert response.status_code == 404
    assert response.json()["error"] == "symbol_not_found"


def test_inheritance_explorer(fake_repo):
    response = client.get(f"/github/inheritance/{fake_repo}/Person")

    assert response.status_code == 200
    data = response.json()

    assert any(child["class"] == "User" for child in data["children"])


def test_graph_endpoint(fake_repo):
    response = client.get(f"/github/graph/{fake_repo}")

    assert response.status_code == 200
    data = response.json()

    relations = {e["relation"] for e in data["edges"]}
    assert "INHERITS" in relations
    assert all("name" in n for n in data["nodes"])


def test_repo_not_found_is_structured():
    response = client.get("/github/analyze/this-repo-does-not-exist")

    assert response.status_code == 404
    body = response.json()
    assert body["error"] == "repository_not_found"
    assert "message" in body


def test_invalid_clone_url():
    response = client.post(
        "/github/clone", json={"url": "https://gitlab.com/x/y"}
    )

    assert response.status_code == 422
    assert response.json()["error"] == "invalid_repository_url"


def test_unsupported_language(tmp_path, monkeypatch):
    repo = tmp_path / "javarepo"
    repo.mkdir()
    (repo / "Main.java").write_text("class Main {}")

    monkeypatch.setattr(github_service, "REPOS_DIR", tmp_path)
    AnalysisService.invalidate("javarepo")

    response = client.get("/github/analyze/javarepo")

    assert response.status_code == 422
    body = response.json()
    assert body["supported"] is False
    assert body["language"] == "Java"
    assert "coming soon" in body["message"]

    AnalysisService.invalidate("javarepo")


def test_chat_without_api_key(fake_repo, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    response = client.post(
        f"/github/chat/{fake_repo}", json={"message": "Explain this repo"}
    )

    assert response.status_code == 503
    assert response.json()["error"] == "ai_unavailable"
