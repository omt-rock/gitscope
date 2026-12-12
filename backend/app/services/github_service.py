import os
import logging
from pathlib import Path

import httpx
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

from app.database.db import (
    get_cached_profile,
    save_profile_cache,
    get_cached_repositories,
    save_repository_cache
)

# Load .env from the project root
BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

GITHUB_API_URL = "https://api.github.com"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


class GitHubAPIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(message)

async def make_github_request(url: str, params=None):

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                url,
                headers=HEADERS,
                params=params
            )

    except httpx.TimeoutException:
        logger.error("GitHub API request timed out: %s", url)

        raise GitHubAPIError(
            504,
            "GitHub request timed out. Please try again."
        )

    except httpx.RequestError as error:
        logger.error("GitHub API connection error: %s", error)

        raise GitHubAPIError(
            502,
            "Unable to connect to GitHub. Check your internet connection."
        )

    if response.status_code == 404:
        raise GitHubAPIError(404, "GitHub user not found")

    if response.status_code in (403, 429):
        logger.warning(
            "GitHub API rate limit or access restriction: %s",
            response.status_code
        )

        raise GitHubAPIError(
            response.status_code,
            "GitHub API rate limit or access restriction"
        )

    if response.status_code >= 400:
        logger.error(
            "GitHub API returned HTTP %s",
            response.status_code
        )

        raise GitHubAPIError(
            response.status_code,
            "GitHub API request failed"
        )

    try:
        return response.json()

    except ValueError:
        logger.error("GitHub API returned invalid JSON: %s", url)

        raise GitHubAPIError(
            502,
            "GitHub returned an invalid response. Please try again."
        )

async def fetch_user_profile(username: str):

    # Step 1: Check SQLite cache
    cached_profile = get_cached_profile(username)

    if cached_profile is not None:
        logger.info(f"Cache HIT: Profile for {username}")
        return cached_profile

    logger.info(f"Cache MISS: Fetching profile for {username} from GitHub")

    # Step 2: Fetch profile from GitHub API
    url = f"{GITHUB_API_URL}/users/{username}"

    profile_data = await make_github_request(url)

    # Step 3: Save fresh data in SQLite
    save_profile_cache(username, profile_data)

    logger.info(f"Cache UPDATED: Profile for {username}")

    # Step 4: Return profile data
    return profile_data


async def fetch_user_repositories(username: str):

    # Step 1: Check SQLite cache
    cached_repositories = get_cached_repositories(username)

    if cached_repositories is not None:

        # Validate cached repository structure
        if (
            isinstance(cached_repositories, list)
            and all(isinstance(repo, dict) for repo in cached_repositories)
        ):
            logger.info(f"Cache HIT: Repositories for {username}")
            return cached_repositories

        logger.warning(
            "Invalid cached repository data for %s",
            username
        )

    logger.info(f"Cache MISS: Fetching repositories for {username} from GitHub")

    # Step 2: Fetch repositories from GitHub API
    url = f"{GITHUB_API_URL}/users/{username}/repos"

    params = {
        "sort": "updated",
        "per_page": 100
    }

    repository_data = await make_github_request(url, params)

    # Step 3: Validate GitHub response
    if (
        not isinstance(repository_data, list)
        or not all(isinstance(repo, dict) for repo in repository_data)
    ):
        logger.error(
            "GitHub returned an unexpected repository response for %s",
            username
        )

        raise GitHubAPIError(
            502,
            "GitHub returned an unexpected repositories response."
        )

    # Step 4: Save valid data in SQLite
    save_repository_cache(username, repository_data)

    logger.info(f"Cache UPDATED: Repositories for {username}")

    return repository_data