"""Central exception types for RepoMind.

Every error the API can produce maps to one of these, so routers never
leak raw tracebacks and the frontend always receives meaningful JSON:

    {
        "error": "repository_not_found",
        "message": "Repository 'foo' has not been cloned yet."
    }
"""


class RepoMindError(Exception):
    """Base class for all expected RepoMind errors."""

    status_code = 400
    error_code = "repomind_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidRepositoryURL(RepoMindError):
    status_code = 422
    error_code = "invalid_repository_url"


class RepositoryNotFound(RepoMindError):
    status_code = 404
    error_code = "repository_not_found"


class CloneFailed(RepoMindError):
    status_code = 502
    error_code = "clone_failed"


class PrivateRepository(RepoMindError):
    status_code = 403
    error_code = "private_repository"


class UnsupportedLanguage(RepoMindError):
    status_code = 422
    error_code = "unsupported_language"

    def __init__(self, message: str, language: str | None = None):
        super().__init__(message)
        self.language = language


class FileNotFoundInRepository(RepoMindError):
    status_code = 404
    error_code = "file_not_found"


class AnalysisFailed(RepoMindError):
    status_code = 500
    error_code = "analysis_failed"


class AIUnavailable(RepoMindError):
    status_code = 503
    error_code = "ai_unavailable"
