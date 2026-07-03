"""FastAPI exception handlers — RepoMind should never crash.

Registered once in main.py. Expected errors return structured JSON;
unexpected ones are logged and return a generic 500 payload.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import RepoMindError, UnsupportedLanguage

logger = logging.getLogger("repomind")


def register_error_handlers(app: FastAPI) -> None:

    @app.exception_handler(UnsupportedLanguage)
    async def unsupported_language_handler(
        request: Request, exc: UnsupportedLanguage
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.error_code,
                "message": exc.message,
                "supported": False,
                "language": exc.language,
            },
        )

    @app.exception_handler(RepoMindError)
    async def repomind_error_handler(request: Request, exc: RepoMindError):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.error_code,
                "message": exc.message,
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s %s", request.method, request.url)
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_error",
                "message": "Something went wrong on our side. Please try again.",
            },
        )
