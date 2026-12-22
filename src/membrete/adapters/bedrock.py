from __future__ import annotations

import json

from .base import Completion


class BedrockConverseAdapter:
    name = "bedrock"

    def __init__(self, *, region: str | None = None, temperature: float = 0.0) -> None:
        try:
            import boto3  # type: ignore
        except ImportError as exc:
            raise RuntimeError("install the `bedrock` extra: pip install -e '.[bedrock]'") from exc
        self.client = boto3.client("bedrock-runtime", region_name=region)
        self.temperature = temperature

    def complete(self, *, system: str, prompt: str, model: str) -> Completion:
        result = self.client.converse(
            modelId=model,
            system=[{"text": system}],
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"temperature": self.temperature},
        )
        blocks = result["output"]["message"]["content"]
        text = "\n".join(block.get("text", "") for block in blocks if "text" in block)
        metadata = {
            "usage": result.get("usage", {}),
            "metrics": result.get("metrics", {}),
            "stop_reason": result.get("stopReason"),
        }
        # Force early validation while preserving the raw text for the run record.
        json.loads(text)
        return Completion(text=text, model=model, metadata=metadata)
