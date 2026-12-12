from fastapi.testclient import TestClient

from app.main import app
from unittest.mock import AsyncMock
from app.services.github_service import GitHubAPIError
import xml.etree.ElementTree as ET

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to GitScope",
        "status": "running"
    }


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }

def test_get_profile(monkeypatch):
    mock_profile = {
        "login": "torvalds",
        "name": "Linus Torvalds",
        "public_repos": 5
    }

    monkeypatch.setattr(
        "app.routes.profile.fetch_user_profile",
        AsyncMock(return_value=mock_profile)
    )

    response = client.get("/api/profile/torvalds")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"] == mock_profile

def test_get_repositories(monkeypatch):
    mock_repositories = [
        {
            "name": "linux",
            "stargazers_count": 100
        },
        {
            "name": "test-project",
            "stargazers_count": 50
        }
    ]

    monkeypatch.setattr(
        "app.routes.repositories.fetch_user_repositories",
        AsyncMock(return_value=mock_repositories)
    )

    response = client.get("/api/repositories/torvalds")

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["total"] == 2
    assert response.json()["data"] == mock_repositories

def test_profile_not_found(monkeypatch):
    async def mock_fetch_profile(username):
        raise GitHubAPIError(404, "GitHub user not found")

    monkeypatch.setattr(
        "app.routes.profile.fetch_user_profile",
        mock_fetch_profile
    )

    response = client.get("/api/profile/nonexistentuser123")

    assert response.status_code == 404
    assert response.json()["detail"] == "GitHub user not found"

def test_repositories_not_found(monkeypatch):
    async def mock_fetch_repositories(username):
        raise GitHubAPIError(404, "GitHub user not found")

    monkeypatch.setattr(
        "app.routes.repositories.fetch_user_repositories",
        mock_fetch_repositories
    )

    response = client.get("/api/repositories/nonexistentuser123")

    assert response.status_code == 404
    assert response.json()["detail"] == "GitHub user not found"

def test_export_json(monkeypatch):
    mock_profile = {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }

    mock_repositories = [
        {
            "name": "linux",
            "stargazers_count": 100
        }
    ]

    monkeypatch.setattr(
        "app.routes.exports.fetch_user_profile",
        AsyncMock(return_value=mock_profile)
    )

    monkeypatch.setattr(
        "app.routes.exports.fetch_user_repositories",
        AsyncMock(return_value=mock_repositories)
    )

    response = client.get("/api/export/torvalds/json")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"

    data = response.json()

    assert data["profile"] == mock_profile
    assert data["repositories"] == mock_repositories
    assert "torvalds_gitscope.json" in response.headers["content-disposition"]

def test_export_xml(monkeypatch):
    mock_profile = {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }

    mock_repositories = [
        {
            "name": "linux",
            "stargazers_count": 100
        }
    ]

    monkeypatch.setattr(
        "app.routes.exports.fetch_user_profile",
        AsyncMock(return_value=mock_profile)
    )

    monkeypatch.setattr(
        "app.routes.exports.fetch_user_repositories",
        AsyncMock(return_value=mock_repositories)
    )

    response = client.get("/api/export/torvalds/xml")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/xml"

    root = ET.fromstring(response.content)

    assert root.tag == "GitScope"
    assert root.find("./Profile/login").text == "torvalds"
    assert root.find("./Repositories/Repository/name").text == "linux"

    assert "torvalds_gitscope.xml" in response.headers["content-disposition"]