from fastapi import APIRouter, HTTPException, Path

from app.services.github_service import (
    fetch_user_repositories,
    GitHubAPIError
)

router = APIRouter()


@router.get("/repositories/{username}")
async def get_repositories(
    username: str = Path(
        ...,
        min_length=1,
        max_length=39,
        pattern=r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?$",
        description="GitHub username"
    )
):

    try:
        repositories = await fetch_user_repositories(username)

        return {
            "success": True,
            "total": len(repositories),
            "data": repositories
        }

    except GitHubAPIError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=error.message
        )