"""
RepoMind — AI setup checker
===========================

Verifies your OpenRouter/OpenAI key and the whole chat pipeline.

Usage (from the backend folder, venv activated):

    python test_ai_setup.py            # check key + live test all models
    python test_ai_setup.py --quick    # check key + test primary model only

It checks, in order:
  1. .env file exists and a key is configured
  2. The key is valid (auth check against the API)
  3. Each model in your chain actually answers (live request)
  4. The full RepoMind ChatService works end-to-end
"""

import argparse
import os
import sys
import time

# Make sure we can import the app no matter where this is run from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

OK = f"{GREEN}[OK]{RESET}"
FAIL = f"{RED}[FAIL]{RESET}"
WARN = f"{YELLOW}[WARN]{RESET}"


def step(title: str):
    print(f"\n{CYAN}--- {title} ---{RESET}")


def check_env() -> tuple[str, str | None]:
    """Returns (provider, key) or exits."""

    step("1. Environment")

    from dotenv import load_dotenv
    load_dotenv()

    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        print(f"{OK} .env file found at {env_path}")
    else:
        print(f"{WARN} No .env file found — relying on shell environment vars")

    openrouter = os.getenv("OPENROUTER_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    if openrouter:
        masked = openrouter[:12] + "..." + openrouter[-4:]
        print(f"{OK} OPENROUTER_API_KEY set ({masked})")
        if not openrouter.startswith("sk-or-"):
            print(f"{WARN} Key doesn't start with 'sk-or-' — is this really "
                  "an OpenRouter key?")
        return "openrouter", openrouter

    if openai_key:
        masked = openai_key[:8] + "..." + openai_key[-4:]
        print(f"{OK} OPENAI_API_KEY set ({masked})")
        return "openai", openai_key

    print(f"{FAIL} No API key found.")
    print("       Create backend/.env with:")
    print("       OPENROUTER_API_KEY=sk-or-v1-...")
    sys.exit(1)


def check_auth(provider: str) -> None:
    """Verifies the key is accepted by the provider."""

    step("2. Key validity")

    if provider == "openrouter":
        # /models is public on OpenRouter, so hit the authenticated
        # /key endpoint instead — it reports usage/limits for YOUR key.
        import json
        import urllib.request

        request = urllib.request.Request(
            "https://openrouter.ai/api/v1/key",
            headers={
                "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}"
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                data = json.load(response).get("data", {})
            print(f"{OK} Key accepted by OpenRouter")
            usage = data.get("usage")
            limit = data.get("limit")
            if usage is not None:
                print(f"     Usage so far: ${usage:.4f}"
                      + (f" / limit ${limit}" if limit else " (no limit set)"))
            if data.get("is_free_tier") is not None:
                tier = "free tier" if data["is_free_tier"] else "paid tier"
                print(f"     Account: {tier}")
        except Exception as exc:
            text = str(exc)
            if "401" in text:
                print(f"{FAIL} Key rejected (401). Double-check the key in .env")
            else:
                print(f"{FAIL} Could not verify key: {text[:200]}")
            sys.exit(1)
    else:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        try:
            models = client.models.list()
            count = len(models.data) if hasattr(models, "data") else "?"
            print(f"{OK} Key accepted — {count} models visible")
        except Exception as exc:
            text = str(exc)
            if "401" in text or "auth" in text.lower():
                print(f"{FAIL} Key rejected (401). Double-check the key in .env")
            else:
                print(f"{FAIL} Could not verify key: {text[:200]}")
            sys.exit(1)


def get_model_chain() -> list[str]:
    from app.services.ai.chat_service import (
        _fallback_models,
        _resolve_provider,
    )

    _, _, primary = _resolve_provider()
    chain = [primary] + [m for m in _fallback_models() if m != primary]
    return chain


def test_models(quick: bool) -> str | None:
    """Sends a tiny live request to each model. Returns first working."""

    step("3. Model availability (live requests)")

    from openai import OpenAI

    provider = "openrouter" if os.getenv("OPENROUTER_API_KEY") else "openai"

    # max_retries=0 so a busy model fails fast instead of sleeping 30s.
    if provider == "openrouter":
        client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            max_retries=0,
            timeout=30.0,
        )
    else:
        client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"), max_retries=0, timeout=30.0
        )

    chain = get_model_chain()
    if quick:
        chain = chain[:1]

    first_working = None

    for model in chain:
        start = time.time()
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": "Reply with the single word: pong"}],
                max_tokens=10,
                temperature=0,
            )
            elapsed = time.time() - start
            answer = (response.choices[0].message.content or "").strip()

            if answer:
                print(f"{OK} {model}  ({elapsed:.1f}s)  ->  \"{answer[:40]}\"")
                if first_working is None:
                    first_working = model
            else:
                print(f"{WARN} {model}  ({elapsed:.1f}s)  ->  empty response")

        except Exception as exc:
            elapsed = time.time() - start
            text = str(exc)
            if "429" in text:
                print(f"{WARN} {model}  ({elapsed:.1f}s)  ->  rate-limited (busy)")
            elif "404" in text or "not a valid model" in text.lower():
                print(f"{FAIL} {model}  ->  model not found (bad slug?)")
            else:
                print(f"{FAIL} {model}  ->  {text[:100]}")

    if first_working is None:
        print(f"\n{FAIL} No model answered. If they were all rate-limited, "
              "wait a minute and rerun.")
    return first_working


def test_chat_service() -> None:
    """Runs the actual RepoMind ChatService against a tiny fake repo."""

    step("4. End-to-end ChatService test")

    import tempfile
    from pathlib import Path
    from unittest.mock import patch

    from app.services import github_service
    from app.services.ai.chat_service import ChatService
    from app.services.analysis_service import AnalysisService

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "testrepo"
        repo.mkdir()
        (repo / "hello.py").write_text(
            'def greet(name):\n    """Says hello."""\n    return f"Hello {name}"\n'
        )

        with patch.object(github_service, "REPOS_DIR", Path(tmp)):
            AnalysisService.invalidate("testrepo")
            try:
                result = ChatService.ask(
                    "testrepo", "What does the greet function do?"
                )
                print(f"{OK} ChatService answered using model: {result['model']}")
                print(f"\n{CYAN}Answer:{RESET}")
                answer = result["answer"]
                print("  " + answer[:400].replace("\n", "\n  "))
                if len(answer) > 400:
                    print("  ...")
            except Exception as exc:
                print(f"{FAIL} ChatService failed: {str(exc)[:300]}")
                sys.exit(1)
            finally:
                AnalysisService.invalidate("testrepo")


def main():
    parser = argparse.ArgumentParser(description="Check RepoMind AI setup")
    parser.add_argument(
        "--quick", action="store_true",
        help="Only test the primary model instead of the whole chain",
    )
    args = parser.parse_args()

    print(f"{CYAN}RepoMind AI setup checker{RESET}")

    provider, _ = check_env()
    check_auth(provider)
    working = test_models(quick=args.quick)

    if working:
        test_chat_service()
        print(f"\n{GREEN}All good! AI chat is ready. "
              f"First available model: {working}{RESET}")
    else:
        print(f"\n{YELLOW}Key is valid but no model responded right now. "
              f"Try again in a minute.{RESET}")
        sys.exit(2)


if __name__ == "__main__":
    main()
