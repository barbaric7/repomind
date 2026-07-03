from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.error_handlers import register_error_handlers
from app.routers import github

app = FastAPI(
    title="RepoMind API",
    description="Transform any GitHub repository into a structured "
    "knowledge graph.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(github.router)


@app.get("/")
def root():
    return {
        "message": "RepoMind Backend is running 🚀",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
