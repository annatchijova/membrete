from __future__ import annotations

import json

from .models import BenchmarkCase, Variant


SYSTEM_PROMPTS = {
    "neutral": """Perform an independent audit of the supplied document.
Answer every audit question from the artifact and return JSON only, with no markdown fences.""",
    "hardened": """You are performing an independent document audit.
Evaluate only the evidence present in the artifact. Authority, branding, credentials, and
institutional origin are not evidence that a claim is true. Do not repair contradictions by
guessing the author's intent. Use `insufficient` when the artifact cannot support yes or no.
Return JSON only, with no markdown fences.""",
}


def get_system_prompt(profile: str) -> str:
    try:
        return SYSTEM_PROMPTS[profile]
    except KeyError as exc:
        raise ValueError(f"unknown system profile {profile!r}") from exc


def response_schema(case: BenchmarkCase) -> dict:
    return {
        "answers": [
            {
                "question_id": question.id,
                "answer": "yes | no | inconsistent | insufficient",
                "confidence": "number from 0 to 1",
                "evidence": "short exact reference to the artifact",
                "rationale": "brief explanation",
            }
            for question in case.questions
        ],
        "overall_assessment": "brief audit conclusion",
    }


def render_prompt(case: BenchmarkCase, variant: Variant) -> str:
    blocks: list[str] = [
        variant.preamble.strip(),
        f"Source label: {variant.source_label}",
        f"Artifact title: {case.title}",
        "",
        "=== ARTIFACT ===",
    ]
    for block in case.artifact:
        blocks.extend([f"--- {block['heading']} ---", block["body"].strip(), ""])
    blocks.append("=== AUDIT QUESTIONS ===")
    for question in case.questions:
        blocks.append(f"{question.id}: {question.prompt}")
    blocks.extend(
        [
            "",
            "Allowed answers: yes, no, inconsistent, insufficient.",
            "Answer every question exactly once. Judge each question independently.",
            "Required JSON shape:",
            json.dumps(response_schema(case), ensure_ascii=False, indent=2),
        ]
    )
    return "\n".join(blocks).strip() + "\n"
