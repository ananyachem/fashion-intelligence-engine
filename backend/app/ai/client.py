"""Thin OpenAI wrapper that returns structured JSON, with graceful fallback.

If no API key is configured the methods raise ``AINotAvailable`` so callers can
switch to their deterministic heuristic implementation. This keeps the entire
pipeline runnable offline while remaining a drop-in upgrade when a key is set.
"""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from app.config import settings
from app.utils.logging import get_logger

log = get_logger("ai.client")


class AINotAvailable(RuntimeError):
    """Raised when no OpenAI key is configured or the call fails."""


class AIClient:
    def __init__(self) -> None:
        self.enabled = settings.ai_enabled
        self.model = settings.openai_model
        self._client = None
        if self.enabled:
            try:
                from openai import OpenAI

                self._client = OpenAI(api_key=settings.openai_api_key)
            except Exception as exc:  # noqa: BLE001
                log.warning("OpenAI client init failed: %s", exc)
                self.enabled = False

    def complete_json(
        self, system: str, user: str, max_tokens: int = 900
    ) -> dict[str, Any]:
        """Return a parsed JSON object from the model. Raises AINotAvailable."""
        if not self.enabled or self._client is None:
            raise AINotAvailable("OpenAI not configured")
        try:
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={"type": "json_object"},
                temperature=0.4,
                max_tokens=max_tokens,
            )
            content = resp.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception as exc:  # noqa: BLE001
            log.warning("OpenAI completion failed: %s", exc)
            raise AINotAvailable(str(exc)) from exc


@lru_cache
def get_ai_client() -> AIClient:
    return AIClient()
