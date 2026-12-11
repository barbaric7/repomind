
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATA_DIR = Path(os.getenv("REPOMIND_DATA_DIR", str(BASE_DIR)))
CACHE_DIR = DATA_DIR / "cache"

CACHE_DIR.mkdir(parents=True, exist_ok=True)


class CacheService:

    @staticmethod
    def get(repo_name: str):
        cache_file = CACHE_DIR / f"{repo_name}.json"

        if not cache_file.exists():
            return None

        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def save(repo_name: str, data):
        cache_file = CACHE_DIR / f"{repo_name}.json"

        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(data, f)
