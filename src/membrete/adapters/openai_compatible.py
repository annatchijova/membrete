from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .base import Completion


class OpenAICompatibleAdapter:
    """Minimal dependency-free adapter for Chat Completions-compatible endpoints."""

    name = "openai-compatible"

    def __init__(
        self,
        *,
        base_url: str,
        api_key_env: str,
        timeout: float = 120.0,
        temperature: float = 0.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self.timeout = timeout
        self.temperature = temperature

    def complete(self, *, system: str, prompt: str, model: str) -> Completion:
        api_key = os.environ.get(self.api_key_env)
        if not api_key:
            raise RuntimeError(f"missing API key environment variable {self.api_key_env}")
        payload = json.dumps(
            {
                "model": model,
                "temperature": self.temperature,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "membrete/0.1",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"endpoint returned HTTP {exc.code}: {detail[:500]}") from exc
        choice = result["choices"][0]
        text = choice["message"]["content"]
        usage = result.get("usage", {})
        return Completion(text=text, model=result.get("model", model), metadata={"usage": usage})
