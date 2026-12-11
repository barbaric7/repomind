"""Repository-level language detection.

Counts source files per language and decides whether RepoMind supports
the repository. MVP supports Python only; anything else returns a
friendly "coming soon" payload.
"""

from pathlib import Path

from app.services.language_service import EXTENSION_MAP

SUPPORTED_LANGUAGES = {
    "python",
    "javascript",
    "typescript",
}
# Extra languages we can *detect* (to name them in the "coming soon"
# message) even though we can't parse them yet.
EXTRA_EXTENSION_MAP = {
    ".scala": "scala",
    ".dart": "dart",
    ".ex": "elixir",
    ".exs": "elixir",
    ".erl": "erlang",
    ".hs": "haskell",
    ".lua": "lua",
    ".r": "r",
    ".jl": "julia",
    ".m": "objective-c",
    ".mm": "objective-c",
    ".pl": "perl",
    ".pm": "perl",
    ".clj": "clojure",
    ".cljs": "clojure",
    ".groovy": "groovy",
    ".sh": "shell",
    ".bash": "shell",
    ".ps1": "powershell",
    ".vue": "vue",
    ".svelte": "svelte",
    ".zig": "zig",
    ".nim": "nim",
    ".v": "vlang",
    ".fs": "fsharp",
    ".vb": "visual-basic",
}

DETECTION_MAP = {**EXTENSION_MAP, **EXTRA_EXTENSION_MAP}

LANGUAGE_LABELS = {
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "java": "Java",
    "cpp": "C++",
    "c": "C",
    "csharp": "C#",
    "go": "Go",
    "rust": "Rust",
    "php": "PHP",
    "ruby": "Ruby",
    "kotlin": "Kotlin",
    "swift": "Swift",
    "scala": "Scala",
    "dart": "Dart",
    "elixir": "Elixir",
    "erlang": "Erlang",
    "haskell": "Haskell",
    "lua": "Lua",
    "r": "R",
    "julia": "Julia",
    "objective-c": "Objective-C",
    "perl": "Perl",
    "clojure": "Clojure",
    "groovy": "Groovy",
    "shell": "Shell",
    "powershell": "PowerShell",
    "vue": "Vue",
    "svelte": "Svelte",
    "zig": "Zig",
    "nim": "Nim",
    "vlang": "V",
    "fsharp": "F#",
    "visual-basic": "Visual Basic",
}

IGNORED_DIRECTORIES = {
    ".git", "node_modules", ".venv", "venv", "__pycache__",
    "dist", "build", ".tox", ".mypy_cache", "vendor",
}


def count_languages(repo_path: Path) -> dict[str, int]:
    """Returns {language: file_count} for all recognized source files."""

    counts: dict[str, int] = {}

    for path in repo_path.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_DIRECTORIES for part in path.parts):
            continue

        language = DETECTION_MAP.get(path.suffix.lower())
        if language:
            counts[language] = counts.get(language, 0) + 1

    return counts


def detect_repository_language(repo_path: Path) -> dict:
    """Detects the primary language and whether RepoMind supports it.

    Returns:
        {
            "language": "Python",       # human label
            "language_key": "python",   # internal key
            "supported": True,
            "message": "...",
            "breakdown": {"python": 40, "javascript": 3},
        }
    """

    counts = count_languages(repo_path)

    if not counts:
        return {
            "language": None,
            "language_key": None,
            "supported": False,
            "message": (
                "No recognizable source files were found in this repository."
            ),
            "breakdown": {},
        }

    primary_key = max(counts, key=lambda key: counts[key])
    primary_label = LANGUAGE_LABELS.get(primary_key, primary_key.title())
    supported = primary_key in SUPPORTED_LANGUAGES

    return {
        "language": primary_label,
        "language_key": primary_key,
        "supported": supported,
        "message": (
            f"{primary_label} repository detected."
            if supported
            else f"{primary_label} support is coming soon."
        ),
        "breakdown": counts,
    }
