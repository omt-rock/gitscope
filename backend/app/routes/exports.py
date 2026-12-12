from fastapi import APIRouter, HTTPException, Path
from fastapi.responses import JSONResponse, Response

import xml.etree.ElementTree as ET

from app.services.github_service import (
    fetch_user_profile,
    fetch_user_repositories,
    GitHubAPIError
)

router = APIRouter()


@router.get("/export/{username}/json")
async def export_json(
    username: str = Path(
        ...,
        min_length=1,
        max_length=39,
        pattern=r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?$",
        description="GitHub username"
    )
):
    try:
        # Fetch GitHub profile
        profile = await fetch_user_profile(username)

        # Fetch GitHub repositories
        repositories = await fetch_user_repositories(username)

        # Combine profile and repository data
        export_data = {
            "profile": profile,
            "repositories": repositories
        }

        return JSONResponse(
            content=export_data,
            headers={
                "Content-Disposition":
                    f'attachment; filename="{username}_gitscope.json"'
            }
        )

    except GitHubAPIError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail=error.message
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to export GitHub data"
        )

@router.get("/export/{username}/xml")
async def export_xml(
    username: str = Path(
        ...,
        min_length=1,
        max_length=39,
        pattern=r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?$",
        description="GitHub username"
    )
):

    try:
        # Fetch GitHub profile
        profile = await fetch_user_profile(username)

        # Fetch GitHub repositories
        repositories = await fetch_user_repositories(username)

        # Create XML root element
        root = ET.Element("GitScope")

        # Create Profile section
        profile_element = ET.SubElement(root, "Profile")

        for key, value in profile.items():
            element = ET.SubElement(profile_element, key)
            element.text = "" if value is None else str(value)

        # Create Repositories section
        repositories_element = ET.SubElement(root, "Repositories")

        for repo in repositories:
            repository_element = ET.SubElement(
                repositories_element,
                "Repository"
            )

            for key, value in repo.items():

                # Handle nested dictionaries and lists
                if isinstance(value, (dict, list)):
                    continue

                element = ET.SubElement(repository_element, key)
                element.text = "" if value is None else str(value)

        # Convert XML tree to string
        xml_data = ET.tostring(
            root,
            encoding="utf-8",
            xml_declaration=True
        )

        return Response(
            content=xml_data,
            media_type="application/xml",
            headers={
                "Content-Disposition":
                    f'attachment; filename="{username}_gitscope.xml"'
            }
        )

    except GitHubAPIError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail=error.message
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to export GitHub data"
        )