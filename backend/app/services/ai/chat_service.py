"""Repository-aware chat backed by any OpenAI-compatible API.

Works with OpenAI directly, or OpenRouter (recommended for free tier).

Environment variables (.env supported):

    # Option A — OpenRouter (free models available)
    OPENROUTER_API_KEY=sk-or-v1-...
    REPOMIND_AI_MODEL=qwen/qwen3-coder:free

    # Option B — OpenAI
    OPENAI_API_KEY=sk-...
    REPOMIND_AI_MODEL=gpt-4o-mini
"""

import os
import re
import time

from dotenv import load_dotenv

from app.core.exceptions import AIUnavailable
from app.services.ai.context_builder import ContextBuilder
from app.services.ai.prompt_builder import PromptBuilder

load_dotenv()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Fallback chain — all slugs verified against OpenRouter's live model
# list. OpenAI's open-weight GPT models first (reliable + strong), then
# fast small models, then big alternatives.
# Override via REPOMIND_AI_FALLBACK_MODELS (comma-separated).
DEFAULT_FALLBACK_MODELS = [
    "openai/gpt-oss-20b:free",                 # OpenAI, fast, reliable
    "openai/gpt-oss-120b:free",                # OpenAI, stronger
    "nvidia/nemotron-nano-9b-v2:free",         # small & quick
    "meta-llama/llama-3.3-70b-instruct:free",  # solid all-rounder
    "google/gemma-4-31b-it:free",              # Google-hosted
    "qwen/qwen3-coder:free",                   # best code quality, busiest
]

# With a long fallback chain, don't linger on a busy model — hop to the
# next one immediately. Total worst-case latency stays low.
MAX_RETRIES_PER_MODEL = 1
RETRY_WAIT_SECONDS = 0


def _fallback_models() -> list[str]:
    raw = os.getenv("REPOMIND_AI_FALLBACK_MODELS", "")
    if raw.strip():
        return [m.strip() for m in raw.split(",") if m.strip()]
    return DEFAULT_FALLBACK_MODELS


def _is_rate_limit(exc: Exception) -> bool:
    text = str(exc).lower()
    return "429" in text or "rate-limit" in text or "rate limit" in text


def _clean_answer(text: str) -> str:
    """Strips markdown that the chat UI renders as literal symbols.

    Models don't always obey the 'plain text only' instruction, so this
    guarantees **bold**, __underline__, ### headings and table pipes
    never reach the frontend. Backticks are kept (they read fine).
    """

    # **bold** / __bold__  ->  plain
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)

    # *italic* / _italic_ (single) -> plain, but leave list dashes alone
    text = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", text)

    # Markdown headings at line start: "### Title" -> "Title"
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)

    # Table remnants: lines made of |---|---| separators
    text = re.sub(r"^\s*\|?[-:| ]+\|?\s*$", "", text, flags=re.MULTILINE)

    # Collapse 3+ blank lines left behind
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def _resolve_provider() -> tuple[str, str | None, str]:
    """Returns (api_key, base_url, default_model) for whichever
    provider is configured. OpenRouter takes priority if both are set."""

    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    if openrouter_key:
        return (
            openrouter_key,
            OPENROUTER_BASE_URL,
            os.getenv("REPOMIND_AI_MODEL", "openai/gpt-oss-20b:free"),
        )

    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        return (
            openai_key,
            None,  # default OpenAI endpoint
            os.getenv("REPOMIND_AI_MODEL", "gpt-4o-mini"),
        )

    raise AIUnavailable(
        "AI chat is not configured. Set OPENROUTER_API_KEY or "
        "OPENAI_API_KEY in the backend environment."
    )


class ChatService:

    @staticmethod
    def _client_and_model():
        api_key, base_url, model = _resolve_provider()

        try:
            from openai import OpenAI
        except ImportError as exc:
            raise AIUnavailable(
                "The 'openai' package is not installed on the backend."
            ) from exc

        # max_retries=0: the SDK's built-in retry sleeps up to ~30s on
        # 429s. We handle failover ourselves — skip to the next model
        # immediately instead of hanging.
        if base_url:
            client = OpenAI(
                api_key=api_key,
                base_url=base_url,
                max_retries=0,
                timeout=45.0,
            )
        else:
            client = OpenAI(api_key=api_key, max_retries=0, timeout=45.0)

        return client, model

    @classmethod
    def ask(
        cls,
        repo_name: str,
        question: str,
        history: list[dict] | None = None,
    ) -> dict:
        """Answers a question about the repository.

        history: optional [{"role": "user"|"assistant", "content": "..."}]
        """

        client, model = cls._client_and_model()

        context = ContextBuilder.build(repo_name, question)
        system_prompt = PromptBuilder.system_prompt(context)

        messages = [{"role": "system", "content": system_prompt}]

        for message in (history or [])[-6:]:
            if message.get("role") in ("user", "assistant") and message.get(
                "content"
            ):
                messages.append(
                    {
                        "role": message["role"],
                        "content": str(message["content"])[:4000],
                    }
                )

        messages.append({"role": "user", "content": question[:4000]})

        # Try the primary model, then fall back through free alternatives
        # when providers are rate-limited (common on :free models).
        using_openrouter = os.getenv("OPENROUTER_API_KEY") is not None

        candidates = [model]
        if using_openrouter:
            candidates += [m for m in _fallback_models() if m != model]

        last_error: Exception | None = None

        for candidate in candidates:
            for attempt in range(MAX_RETRIES_PER_MODEL):
                try:
                    response = client.chat.completions.create(
                        model=candidate,
                        messages=messages,
                        temperature=0.2,
                        # Reasoning models (gpt-oss) also spend output
                        # tokens on hidden thinking — leave headroom so
                        # short answers never get truncated.
                        max_tokens=1200,
                    )
                    answer = response.choices[0].message.content

                    if answer:
                        return {
                            "repository": repo_name,
                            "question": question,
                            "answer": _clean_answer(answer),
                            "model": candidate,
                        }

                    # Empty response — treat like a soft failure, move on.
                    last_error = AIUnavailable("Empty response from model.")
                    break

                except Exception as exc:
                    last_error = exc

                    if _is_rate_limit(exc):
                        # Move straight to the next candidate model.
                        if attempt < MAX_RETRIES_PER_MODEL - 1:
                            if RETRY_WAIT_SECONDS:
                                time.sleep(RETRY_WAIT_SECONDS)
                        continue

                    # Non-rate-limit error (bad key, invalid model, etc.)
                    # — retrying other models won't fix a bad key, but an
                    # invalid model slug is worth skipping past.
                    break

        if last_error and _is_rate_limit(last_error):
            raise AIUnavailable(
                "All free AI models are busy right now. "
                "Please try again in about a minute."
            ) from last_error

        raise AIUnavailable(
            f"AI request failed: {last_error}"
        ) from last_error
