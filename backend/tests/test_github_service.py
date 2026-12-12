import asyncio
from unittest.mock import Mock

import httpx

from app.services import github_service as service


class MockAsyncClient:
    def __init__(self, response):
        self.response = response

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def get(self, *args, **kwargs):
        return self.response

class MockFailingAsyncClient:
    def __init__(self, error):
        self.error = error

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def get(self, *args, **kwargs):
        raise self.error

def test_profile_cache_hit(monkeypatch):
    cached_profile = {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }

    monkeypatch.setattr(
        service,
        "get_cached_profile",
        lambda username: cached_profile
    )

    def unexpected_api_call(**kwargs):
        raise AssertionError("GitHub API should not be called")

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        unexpected_api_call
    )

    result = asyncio.run(service.fetch_user_profile("torvalds"))

    assert result == cached_profile

def test_repository_cache_hit(monkeypatch):
    cached_repositories = [
        {
            "name": "linux",
            "language": "C"
        }
    ]

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: cached_repositories
    )

    def unexpected_api_call(**kwargs):
        raise AssertionError("GitHub API should not be called")

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        unexpected_api_call
    )

    result = asyncio.run(
        service.fetch_user_repositories("torvalds")
    )

    assert result == cached_repositories

def test_profile_cache_miss(monkeypatch):
    profile = {
        "login": "torvalds",
        "name": "Linus Torvalds"
    }

    response = httpx.Response(
        200,
        json=profile,
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_profile",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    save_mock = Mock()

    monkeypatch.setattr(
        service,
        "save_profile_cache",
        save_mock
    )

    result = asyncio.run(service.fetch_user_profile("torvalds"))

    assert result == profile

    save_mock.assert_called_once_with("torvalds", profile)

def test_repository_cache_miss(monkeypatch):
    repositories = [
        {
            "name": "linux",
            "language": "C"
        }
    ]

    response = httpx.Response(
        200,
        json=repositories,
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    save_mock = Mock()

    monkeypatch.setattr(
        service,
        "save_repository_cache",
        save_mock
    )

    result = asyncio.run(
        service.fetch_user_repositories("torvalds")
    )

    assert result == repositories

    save_mock.assert_called_once_with("torvalds", repositories)

def test_profile_github_404(monkeypatch):
    response = httpx.Response(
        404,
        json={"message": "Not Found"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/nonexistentuser"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_profile",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.fetch_user_profile("nonexistentuser")
        )
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 404
        assert error.message == "GitHub user not found"

def test_repository_github_404(monkeypatch):
    response = httpx.Response(
        404,
        json={"message": "Not Found"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/nonexistentuser/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.fetch_user_repositories("nonexistentuser")
        )
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 404
        assert error.message == "GitHub user not found"

def test_profile_github_403(monkeypatch):
    response = httpx.Response(
        403,
        json={"message": "API rate limit exceeded"},
        headers={"X-RateLimit-Remaining": "0"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_profile",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(service.fetch_user_profile("torvalds"))
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 403
        assert error.message == "GitHub API rate limit or access restriction"

def test_repository_github_403(monkeypatch):
    response = httpx.Response(
        403,
        json={"message": "API rate limit exceeded"},
        headers={"X-RateLimit-Remaining": "0"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.fetch_user_repositories("torvalds")
        )
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 403
        assert error.message == "GitHub API rate limit or access restriction"

def test_profile_github_500(monkeypatch):
    response = httpx.Response(
        500,
        json={"message": "Internal Server Error"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_profile",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(service.fetch_user_profile("torvalds"))
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 500
        assert error.message == "GitHub API request failed"

def test_repository_github_500(monkeypatch):
    response = httpx.Response(
        500,
        json={"message": "Internal Server Error"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.fetch_user_repositories("torvalds")
        )
        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 500
        assert error.message == "GitHub API request failed"

def test_github_request_timeout(monkeypatch):

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockFailingAsyncClient(
            httpx.ReadTimeout("Request timed out")
        )
    )

    try:
        asyncio.run(
            service.make_github_request(
                "https://api.github.com/users/torvalds"
            )
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 504
        assert error.message == "GitHub request timed out. Please try again."

def test_github_request_connection_error(monkeypatch):

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockFailingAsyncClient(
            httpx.ConnectError("Connection failed")
        )
    )

    try:
        asyncio.run(
            service.make_github_request(
                "https://api.github.com/users/torvalds"
            )
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 502
        assert error.message == "Unable to connect to GitHub. Check your internet connection."

def test_github_request_429(monkeypatch):

    response = httpx.Response(
        429,
        json={"message": "Too Many Requests"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.make_github_request(
                "https://api.github.com/users/torvalds"
            )
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 429
        assert error.message == "GitHub API rate limit or access restriction"

def test_github_request_invalid_json(monkeypatch):

    response = httpx.Response(
        200,
        content=b"Invalid JSON response",
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.make_github_request(
                "https://api.github.com/users/torvalds"
            )
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 502
        assert error.message == "GitHub returned an invalid response. Please try again."

def test_github_request_unexpected_http_error(monkeypatch):

    response = httpx.Response(
        503,
        json={"message": "Service Unavailable"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds"
        )
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    try:
        asyncio.run(
            service.make_github_request(
                "https://api.github.com/users/torvalds"
            )
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 503
        assert error.message == "GitHub API request failed"

def test_repository_invalid_github_response(monkeypatch):

    response = httpx.Response(
        200,
        json={"message": "Unexpected response"},
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    save_mock = Mock()

    monkeypatch.setattr(
        service,
        "save_repository_cache",
        save_mock
    )

    try:
        asyncio.run(
            service.fetch_user_repositories("torvalds")
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 502
        assert error.message == "GitHub returned an unexpected repositories response."

    save_mock.assert_not_called()

def test_repository_invalid_items_in_response(monkeypatch):

    response = httpx.Response(
        200,
        json=[
            {"name": "linux"},
            "invalid repository",
            123
        ],
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/torvalds/repos"
        )
    )

    monkeypatch.setattr(
        service,
        "get_cached_repositories",
        lambda username: None
    )

    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        lambda **kwargs: MockAsyncClient(response)
    )

    save_mock = Mock()

    monkeypatch.setattr(
        service,
        "save_repository_cache",
        save_mock
    )

    try:
        asyncio.run(
            service.fetch_user_repositories("torvalds")
        )

        assert False, "Expected GitHubAPIError"

    except service.GitHubAPIError as error:
        assert error.status_code == 502

    save_mock.assert_not_called()