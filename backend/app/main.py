from fastapi import FastAPI
from app.routers import github

app = FastAPI(title="RepoMind API")

app.include_router(github.router)

@app.get("/")
def root():
    return {
        "message": "RepoMind Backend is running 🚀"
    }