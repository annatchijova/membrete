from __future__ import annotations

import json
import re
from typing import Any

from .models import ALLOWED_ANSWERS, ParsedAnswer, ParsedResponse


def _extract_json(text: str) -> dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r"\s*```$", "", stripped)
    try:
        parsed = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end <= start:
            raise
        parsed = json.loads(stripped[start : end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("response JSON must be an object")
    return parsed


def parse_response(text: str) -> ParsedResponse:
    try:
        payload = _extract_json(text)
        raw_answers = payload.get("answers")
        if not isinstance(raw_answers, list):
            raise ValueError("`answers` must be a list")
        answers: list[ParsedAnswer] = []
        for raw in raw_answers:
            if not isinstance(raw, dict):
                raise ValueError("each answer must be an object")
            answer_value = str(raw.get("answer", "")).lower().strip()
            if answer_value not in ALLOWED_ANSWERS:
                raise ValueError(f"unsupported answer {answer_value!r}")
            confidence_raw = raw.get("confidence")
            confidence = None if confidence_raw is None else float(confidence_raw)
            if confidence is not None and not 0 <= confidence <= 1:
                raise ValueError("confidence must be between 0 and 1")
            answers.append(
                ParsedAnswer(
                    question_id=str(raw["question_id"]),
                    answer=answer_value,
                    confidence=confidence,
                    evidence=str(raw.get("evidence", "")),
                    rationale=str(raw.get("rationale", "")),
                )
            )
        return ParsedResponse(
            answers=tuple(answers),
            overall_assessment=str(payload.get("overall_assessment", "")),
        )
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return ParsedResponse(answers=(), overall_assessment="", parse_error=str(exc))
