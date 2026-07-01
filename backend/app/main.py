from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import github

app = FastAPI(title="RepoMind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(github.router)


@app.get("/")
def root():
    return {
        "message": "RepoMind Backend is running 🚀"
    }