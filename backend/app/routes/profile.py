from fastapi import APIRouter, HTTPException, Path

from app.services.github_service import (
    fetch_user_profile,
    GitHubAPIError
)

router = APIRouter()


@router.get("/profile/{username}")
async def get_profile(
    username: str = Path(
        ...,
        min_length=1,
        max_length=39,
        pattern=r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?$",
        description="GitHub username"
    )
):

    try:
        profile = await fetch_user_profile(username)

        return {
            "success": True,
            "data": profile
        }

    except GitHubAPIError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=error.message
        )