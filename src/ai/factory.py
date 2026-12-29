from __future__ import annotations

import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

from .base import AIProvider, ProviderError
from .mock_provider import MockProvider


def _get_openrouter_key() -> str | None:
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    return key or None


def available_providers() -> dict[str, str]:
    """Provider ids -> human labels for those that are usable right now."""
    out: dict[str, str] = {}
    if _get_openrouter_key():
        out["gemini"] = "Google Gemini (via OpenRouter)"

    out["demo"] = "Demo mode (offline, no API)"
    return out


def get_provider(name: str = "auto") -> AIProvider:
    name = (name or "auto").lower()
    if name == "auto":
        name = next(iter(available_providers()))  # first real provider, else demo

    if name in ("gemini", "openrouter", "openrouter-gemini"):
        key = _get_openrouter_key()
        if not key:
            raise ProviderError("OPENROUTER_API_KEY is not set")
        from .openrouter_provider import OpenRouterProvider
        return OpenRouterProvider(api_key=key, flavor="gemini")

    if name == "demo":
        return MockProvider()

    raise ProviderError(f"Unknown provider: {name}")
