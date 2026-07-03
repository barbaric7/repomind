from pathlib import Path

from fastapi import APIRouter, Query

from app.core.exceptions import FileNotFoundInRepository
from app.models.github import ChatRequest, CloneRequest
from app.services.ai.chat_service import ChatService
from app.services.analysis_service import AnalysisService
from app.services.code_service import CodeService
from app.services.file_service import build_tree
from app.services.github_service import clone_repository, repository_path
from app.services.intelligence_service import IntelligenceService
from app.services.search_service import SearchService
from app.services.statistics_service import StatisticsService

router = APIRouter(prefix="/github", tags=["GitHub"])


# ---------------- Repository handling ----------------

@router.post("/clone")
def clone_repo(repo: CloneRequest):

    result = clone_repository(repo.url, force=repo.force)

    if not result["already_cloned"]:
        AnalysisService.invalidate(result["repo_name"])

    language = AnalysisService.get_language(result["repo_name"])

    return {
        "status": "success",
        "repo_name": result["repo_name"],
        "path": result["path"],
        "already_cloned": result["already_cloned"],
        "language": language["language"],
        "supported": language["supported"],
        "message": language["message"],
    }


@router.get("/language/{repo_name}")
def get_language(repo_name: str):

    return AnalysisService.get_language(repo_name)


@router.get("/tree/{repo_name}")
def get_repository_tree(repo_name: str):

    repo_path = repository_path(repo_name)

    return {"tree": build_tree(repo_path)}


@router.get("/file/{repo_name}")
def get_file(repo_name: str, path: str):

    try:
        content = CodeService.read_file(repo_name, path)
    except FileNotFoundError as exc:
        raise FileNotFoundInRepository(str(exc)) from exc

    return {
        "path": path,
        "content": content,
    }


# ---------------- Analysis ----------------

@router.get("/analyze/{repo_name}")
def analyze_repository(repo_name: str):

    return AnalysisService.get_summary(repo_name)


@router.get("/graph/{repo_name}")
def graph(repo_name: str):

    return AnalysisService.serialize_graph(repo_name)


@router.get("/statistics/{repo_name}")
def statistics(repo_name: str):

    return StatisticsService.get_statistics(repo_name)


# ---------------- Search ----------------

@router.get("/search/{repo_name}")
def search(
    repo_name: str,
    q: str = Query("", description="Search query"),
    type: str | None = Query(
        None,
        description="function | class | variable | import | "
        "decorator | attribute | file",
    ),
    limit: int = Query(50, ge=1, le=200),
):

    return SearchService.search(repo_name, q, type, limit)


# ---------------- Intelligence ----------------

@router.get("/symbol/{repo_name}/{symbol_name}")
def symbol(repo_name: str, symbol_name: str):

    return IntelligenceService.symbol_details(repo_name, symbol_name)


@router.get("/calls/{repo_name}/{function_name}")
def calls(repo_name: str, function_name: str):

    return IntelligenceService.call_info(repo_name, function_name)


@router.get("/dependencies/{repo_name}")
def dependencies(repo_name: str, module: str):

    return IntelligenceService.module_dependencies(repo_name, module)


@router.get("/inheritance/{repo_name}/{class_name}")
def inheritance(repo_name: str, class_name: str):

    return IntelligenceService.inheritance_info(repo_name, class_name)


# ---------------- AI ----------------

@router.post("/chat/{repo_name}")
def chat(repo_name: str, request: ChatRequest):

    # Analysis must exist (and repo must be supported) before chatting.
    AnalysisService.ensure_supported(repo_name)

    return ChatService.ask(
        repo_name,
        request.message,
        history=request.history,
    )
