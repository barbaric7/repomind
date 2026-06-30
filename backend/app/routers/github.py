from fastapi import APIRouter

from app.models.github import CloneRequest
from app.services.github_service import clone_repository
from pathlib import Path
from app.services.file_service import build_tree
from app.services.repository_analyzer import RepositoryAnalyzer

router = APIRouter(
    prefix="/github",
    tags=["GitHub"]
)


@router.post("/clone")
def clone_repo(request: CloneRequest):

    path = clone_repository(request.url)

    return {
        "status": "success",
        "path": path
    }


@router.get("/tree/{repo_name}")
def get_repository_tree(repo_name: str):

    repo_path = Path("repos") / repo_name

    if not repo_path.exists():
        return {
            "error": "Repository not found"
        }

    return build_tree(repo_path)

@router.get("/analyze/{repo_name}")
def analyze_repository(repo_name: str):

    result = RepositoryAnalyzer.analyze_python_repository(
        f"repos/{repo_name}"
    )

    return {
        "functions": len(result["functions"]),
        "classes": len(result["classes"]),
        "imports": len(result["imports"]),
    }