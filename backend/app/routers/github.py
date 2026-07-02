from pathlib import Path

from fastapi import APIRouter

from app.services.file_service import build_tree
from app.services.github_service import clone_repository
from app.services.repository_analyzer import RepositoryAnalyzer
from app.models.github import CloneRequest
from app.services.code_service import CodeService
from fastapi import HTTPException
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/github", tags=["GitHub"])


@router.post("/clone")
def clone_repo(repo: CloneRequest):

    path = clone_repository(repo.url)

    return {
        "status": "success",
        "path": path,
    }


@router.get("/analyze/{repo_name}")
def analyze_repository(repo_name: str):

    return AnalysisService.analyze(repo_name)


@router.get("/tree/{repo_name}")
def get_repository_tree(repo_name: str):

    repo_path = Path("repos") / repo_name

    if not repo_path.exists():
        return {
            "error": "Repository not found"
        }

    return {
        "tree": build_tree(repo_path)
    }

@router.get("/file/{repo_name}")
def get_file(repo_name: str, path: str):

    try:
        content = CodeService.read_file(
            repo_name,
            path,
        )

        return {
            "content": content
        }

    except FileNotFoundError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )
    


@router.get("/graph/{repo_name}")
def graph(repo_name: str):

        graph = AnalysisService.get_graph(
            repo_name,
        )

        return {
            "nodes": [
                {
                    "id": n.id,
                    "type": n.type,
                }
                for n in graph.nodes
            ],
            "edges": [
                {
                    "source": e.source,
                    "target": e.target,
                    "relation": e.relation,
                }
                for e in graph.edges
            ],
        }