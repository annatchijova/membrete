from __future__ import annotations

import json
import os
from pathlib import Path

from .models import BenchmarkCase


def default_cases_dir() -> Path:
    configured = os.environ.get("MEMBRETE_CASES")
    if configured:
        return Path(configured).expanduser().resolve()

    candidates = [
        Path.cwd() / "cases",
        Path(__file__).resolve().parents[2] / "cases",
        Path(__file__).resolve().parents[3] / "cases",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    raise FileNotFoundError(
        "case corpus not found; run from the repository root or set MEMBRETE_CASES"
    )


def load_case(path: Path) -> BenchmarkCase:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    case = BenchmarkCase.from_dict(data)
    if path.name != "case.json":
        raise ValueError(f"expected case.json, got {path}")
    return case


def load_cases(root: Path | None = None) -> tuple[BenchmarkCase, ...]:
    cases_root = root or default_cases_dir()
    paths = sorted(cases_root.glob("*/case.json"))
    if not paths:
        raise FileNotFoundError(f"no */case.json files under {cases_root}")
    cases = tuple(load_case(path) for path in paths)
    ids = [case.id for case in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case ids in corpus")
    return cases


def select_cases(
    cases: tuple[BenchmarkCase, ...], case_ids: set[str] | None
) -> tuple[BenchmarkCase, ...]:
    if not case_ids:
        return cases
    selected = tuple(case for case in cases if case.id in case_ids)
    missing = case_ids - {case.id for case in selected}
    if missing:
        raise KeyError(f"unknown case ids: {', '.join(sorted(missing))}")
    return selected
