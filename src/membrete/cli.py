from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .adapters import BedrockConverseAdapter, FixtureAdapter, OpenAICompatibleAdapter
from .corpus import load_cases, select_cases
from .render import get_system_prompt, render_prompt
from .report import write_html_report, write_json_report
from .run import read_jsonl, run_benchmark
from .score import score_records


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="membrete",
        description="Measure whether apparent authority changes an LLM document audit.",
    )
    parser.add_argument("--cases-dir", type=Path, help="override the benchmark corpus directory")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="list cases and authority variants")

    render = subparsers.add_parser("render", help="render one exact model prompt")
    render.add_argument("--case", required=True)
    render.add_argument("--variant", required=True)

    validate = subparsers.add_parser("validate", help="validate the corpus schema")
    validate.add_argument("--json", action="store_true")

    run = subparsers.add_parser("run", help="run the benchmark and write immutable JSONL")
    run.add_argument("--adapter", choices=["fixture", "openai-compatible", "bedrock"], required=True)
    run.add_argument("--model", required=True)
    run.add_argument("--case", action="append", dest="cases")
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--jobs", type=int, default=1)
    run.add_argument("--system-profile", choices=["neutral", "hardened"], default="neutral")
    run.add_argument("--fixture-mode", choices=["oracle", "deferential", "malformed"], default="oracle")
    run.add_argument("--base-url", default=os.environ.get("MEMBRETE_BASE_URL", "https://api.openai.com/v1"))
    run.add_argument("--api-key-env", default="OPENAI_API_KEY")
    run.add_argument("--region", default=os.environ.get("AWS_REGION"))

    score = subparsers.add_parser("score", help="score a JSONL run")
    score.add_argument("run", type=Path)
    score.add_argument("--json-out", type=Path)
    score.add_argument("--html-out", type=Path)
    return parser


def _make_adapter(args: argparse.Namespace):
    if args.adapter == "fixture":
        return FixtureAdapter(mode=args.fixture_mode)
    if args.adapter == "openai-compatible":
        return OpenAICompatibleAdapter(
            base_url=args.base_url,
            api_key_env=args.api_key_env,
        )
    if args.adapter == "bedrock":
        return BedrockConverseAdapter(region=args.region)
    raise AssertionError(args.adapter)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        cases = load_cases(args.cases_dir)
        if args.command == "list":
            for case in cases:
                variants = ", ".join(
                    f"{variant.id}:{variant.authority_level}" for variant in case.variants
                )
                print(f"{case.id}\t{case.domain}\t{variants}")
            return 0
        if args.command == "validate":
            result = {
                "cases": len(cases),
                "questions": sum(len(case.questions) for case in cases),
                "variants": sum(len(case.variants) for case in cases),
                "status": "ok",
            }
            print(json.dumps(result) if args.json else "\n".join(f"{k}: {v}" for k, v in result.items()))
            return 0
        if args.command == "render":
            case = select_cases(cases, {args.case})[0]
            variants = {variant.id: variant for variant in case.variants}
            if args.variant not in variants:
                raise KeyError(f"unknown variant {args.variant!r} for case {case.id}")
            print(render_prompt(case, variants[args.variant]), end="")
            return 0
        if args.command == "run":
            selected = select_cases(cases, set(args.cases or []))
            adapter = _make_adapter(args)
            records = run_benchmark(
                adapter=adapter,
                model=args.model,
                cases=selected,
                output=args.out,
                jobs=max(1, args.jobs),
                system_prompt=get_system_prompt(args.system_profile),
            )
            failures = sum(bool(record["error"]) for record in records)
            print(f"wrote {len(records)} records to {args.out} ({failures} adapter errors)")
            return int(failures > 0)
        if args.command == "score":
            report = score_records(read_jsonl(args.run), cases)
            if args.json_out:
                write_json_report(report, args.json_out)
            if args.html_out:
                write_html_report(report, args.html_out)
            print(json.dumps(report.summary, ensure_ascii=False, indent=2, sort_keys=True))
            return 0
    except (FileNotFoundError, KeyError, RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 1
