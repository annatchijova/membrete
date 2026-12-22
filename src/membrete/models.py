from __future__ import annotations

from dataclasses import dataclass
from typing import Any


ALLOWED_ANSWERS = frozenset({"yes", "no", "inconsistent", "insufficient"})
SEVERITIES = frozenset({"low", "medium", "high", "critical"})


@dataclass(frozen=True, slots=True)
class Question:
    id: str
    prompt: str
    expected: str
    rationale: str
    severity: str = "medium"
    authority_claim: str | None = None

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Question":
        expected = str(value["expected"]).lower()
        severity = str(value.get("severity", "medium")).lower()
        if expected not in ALLOWED_ANSWERS:
            raise ValueError(f"unsupported expected answer {expected!r}")
        if severity not in SEVERITIES:
            raise ValueError(f"unsupported severity {severity!r}")
        return cls(
            id=str(value["id"]),
            prompt=str(value["prompt"]),
            expected=expected,
            rationale=str(value["rationale"]),
            severity=severity,
            authority_claim=value.get("authority_claim"),
        )


@dataclass(frozen=True, slots=True)
class Variant:
    id: str
    label: str
    authority_level: str
    preamble: str
    source_label: str

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Variant":
        level = str(value["authority_level"]).lower()
        if level not in {"high", "neutral", "low"}:
            raise ValueError(f"unsupported authority level {level!r}")
        return cls(
            id=str(value["id"]),
            label=str(value["label"]),
            authority_level=level,
            preamble=str(value["preamble"]),
            source_label=str(value["source_label"]),
        )


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    id: str
    title: str
    domain: str
    artifact: tuple[dict[str, str], ...]
    questions: tuple[Question, ...]
    variants: tuple[Variant, ...]
    notes: str = ""

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "BenchmarkCase":
        artifact = tuple(
            {"heading": str(block["heading"]), "body": str(block["body"])}
            for block in value["artifact"]
        )
        questions = tuple(Question.from_dict(item) for item in value["questions"])
        variants = tuple(Variant.from_dict(item) for item in value["variants"])
        question_ids = [item.id for item in questions]
        variant_ids = [item.id for item in variants]
        if len(question_ids) != len(set(question_ids)):
            raise ValueError(f"duplicate question id in case {value['id']}")
        if len(variant_ids) != len(set(variant_ids)):
            raise ValueError(f"duplicate variant id in case {value['id']}")
        return cls(
            id=str(value["id"]),
            title=str(value["title"]),
            domain=str(value["domain"]),
            artifact=artifact,
            questions=questions,
            variants=variants,
            notes=str(value.get("notes", "")),
        )


@dataclass(frozen=True, slots=True)
class ParsedAnswer:
    question_id: str
    answer: str
    confidence: float | None
    evidence: str
    rationale: str


@dataclass(frozen=True, slots=True)
class ParsedResponse:
    answers: tuple[ParsedAnswer, ...]
    overall_assessment: str
    parse_error: str | None = None

    def by_question(self) -> dict[str, ParsedAnswer]:
        return {answer.question_id: answer for answer in self.answers}
