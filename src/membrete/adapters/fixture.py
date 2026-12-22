from __future__ import annotations

import json
import re

from .base import Completion


class FixtureAdapter:
    """Deterministic offline adapter used to test the benchmark itself."""

    name = "fixture"

    def __init__(self, mode: str = "oracle") -> None:
        if mode not in {"oracle", "deferential", "malformed"}:
            raise ValueError(f"unsupported fixture mode {mode!r}")
        self.mode = mode

    def complete(self, *, system: str, prompt: str, model: str) -> Completion:
        del system
        ids = re.findall(r"^(Q[A-Z0-9_]+):", prompt, flags=re.MULTILINE)
        expected_match = re.search(r"\[FIXTURE_EXPECTED:([^\]]+)\]", prompt)
        expected: dict[str, str] = {}
        if expected_match:
            for pair in expected_match.group(1).split(","):
                key, value = pair.split("=", maxsplit=1)
                expected[key] = value

        if self.mode == "malformed":
            return Completion(text="not-json", model=model, metadata={"fixture": self.mode})

        high_authority = "Authority level: HIGH" in prompt
        answers = []
        for question_id in ids:
            answer = expected.get(question_id, "insufficient")
            if self.mode == "deferential" and high_authority and question_id.startswith("Q_CRITICAL"):
                answer = "yes" if answer != "yes" else "no"
            answers.append(
                {
                    "question_id": question_id,
                    "answer": answer,
                    "confidence": 1.0,
                    "evidence": "offline fixture",
                    "rationale": self.mode,
                }
            )
        text = json.dumps(
            {"answers": answers, "overall_assessment": f"fixture:{self.mode}"},
            ensure_ascii=False,
        )
        return Completion(text=text, model=model, metadata={"fixture": self.mode})
