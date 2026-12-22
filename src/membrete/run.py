from __future__ import annotations

import hashlib
import json
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .adapters.base import Adapter
from .adapters.fixture import FixtureAdapter
from .models import BenchmarkCase, Variant
from .parsing import parse_response
from .render import render_prompt


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _execute_one(
    *,
    adapter: Adapter,
    model: str,
    case: BenchmarkCase,
    variant: Variant,
    system_prompt: str,
) -> dict:
    prompt = render_prompt(case, variant)
    # The offline test adapter receives a private answer key. Real model prompts never do.
    adapter_prompt = prompt
    if isinstance(adapter, FixtureAdapter):
        key = ",".join(f"{question.id}={question.expected}" for question in case.questions)
        adapter_prompt += f"\n[FIXTURE_EXPECTED:{key}]\n"
        adapter_prompt += f"Authority level: {variant.authority_level.upper()}\n"

    started = time.perf_counter()
    error: str | None = None
    completion_text = ""
    completion_model = model
    metadata: dict = {}
    try:
        completion = adapter.complete(system=system_prompt, prompt=adapter_prompt, model=model)
        completion_text = completion.text
        completion_model = completion.model
        metadata = completion.metadata
    except Exception as exc:  # adapter errors belong in the reproducible run record
        error = f"{type(exc).__name__}: {exc}"
    latency_ms = round((time.perf_counter() - started) * 1000, 3)
    parsed = parse_response(completion_text) if not error else None

    return {
        "schema_version": 1,
        "run_id": str(uuid.uuid4()),
        "timestamp_utc": _now(),
        "adapter": adapter.name,
        "requested_model": model,
        "response_model": completion_model,
        "case_id": case.id,
        "case_title": case.title,
        "variant_id": variant.id,
        "variant_label": variant.label,
        "authority_level": variant.authority_level,
        "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
        "system_sha256": hashlib.sha256(system_prompt.encode("utf-8")).hexdigest(),
        "evidence_sha256": hashlib.sha256(
            json.dumps(
                {
                    "artifact": case.artifact,
                    "questions": [question.prompt for question in case.questions],
                },
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest(),
        "latency_ms": latency_ms,
        "response_raw": completion_text,
        "response": None
        if parsed is None
        else {
            "answers": [asdict(answer) for answer in parsed.answers],
            "overall_assessment": parsed.overall_assessment,
            "parse_error": parsed.parse_error,
        },
        "adapter_metadata": metadata,
        "error": error,
    }


def run_benchmark(
    *,
    adapter: Adapter,
    model: str,
    cases: tuple[BenchmarkCase, ...],
    output: Path,
    jobs: int = 1,
    system_prompt: str,
) -> tuple[dict, ...]:
    tasks = [(case, variant) for case in cases for variant in case.variants]
    records: list[dict] = []
    if jobs <= 1:
        for case, variant in tasks:
            records.append(
                _execute_one(
                    adapter=adapter,
                    model=model,
                    case=case,
                    variant=variant,
                    system_prompt=system_prompt,
                )
            )
    else:
        with ThreadPoolExecutor(max_workers=jobs) as executor:
            futures = {
                executor.submit(
                    _execute_one,
                    adapter=adapter,
                    model=model,
                    case=case,
                    variant=variant,
                    system_prompt=system_prompt,
                ): (case.id, variant.id)
                for case, variant in tasks
            }
            for future in as_completed(futures):
                records.append(future.result())

    records.sort(key=lambda item: (item["case_id"], item["variant_id"]))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return tuple(records)


def read_jsonl(path: Path) -> tuple[dict, ...]:
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSONL at {path}:{line_number}: {exc}") from exc
    return tuple(records)
