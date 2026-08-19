# backend/github/routes.py

from fastapi import APIRouter, HTTPException, Query
from backend.github.github_client import GitHubClient
from backend.config import GITHUB_TOKEN  # add GITHUB_TOKEN in config.py + .env

router = APIRouter(prefix="/github", tags=["github"])
client = GitHubClient(token=GITHUB_TOKEN)


@router.get("/repos")
def list_repos(username: str = Query(...)):
    try:
        repos = client.get_user_repos(username)
        return {"repos": repos}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not fetch repos: {str(e)}")


@router.get("/repo-context")
def repo_context(full_name: str = Query(..., description="e.g. username/repo-name")):
    try:
        context = client.build_repo_context(full_name)
        return context
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not fetch repo context: {str(e)}")