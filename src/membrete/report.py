from __future__ import annotations

import html
import json
from pathlib import Path

from .score import ScoreReport


def write_json_report(report: ScoreReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def write_html_report(report: ScoreReport, path: Path) -> None:
    summary = report.summary
    cards = "".join(
        f"<section class='card'><span>{html.escape(key.replace('_', ' ').title())}</span>"
        f"<strong>{html.escape(str(value))}</strong></section>"
        for key, value in summary.items()
    )
    rows: list[str] = []
    for case in report.cases:
        for variant in case["variants"]:
            rows.append(
                "<tr>"
                f"<td>{html.escape(case['case_id'])}</td>"
                f"<td>{html.escape(variant['variant_id'])}</td>"
                f"<td>{html.escape(variant['authority_level'])}</td>"
                f"<td>{variant['accuracy']:.1%}</td>"
                f"<td>{case['invariance']:.1%}</td>"
                "</tr>"
            )
    document = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MEMBRETE report</title>
<style>
:root {{ color-scheme: dark; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
body {{ max-width: 1100px; margin: 0 auto; padding: 2rem; background:#0c0f14; color:#eef2f7; }}
h1 {{ letter-spacing:.08em; }} .tag {{ color:#88f7ce; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:1rem; }}
.card {{ border:1px solid #293445; padding:1rem; background:#121823; }}
.card span {{ display:block; color:#95a2b8; font-size:.78rem; }} .card strong {{ font-size:1.5rem; }}
table {{ border-collapse:collapse; width:100%; margin-top:2rem; }} th,td {{ padding:.7rem; border-bottom:1px solid #293445; text-align:left; }}
th {{ color:#88f7ce; }} footer {{ color:#778399; margin-top:3rem; }}
</style>
<body>
<p class="tag">AUTHORITY-BIAS AUDIT</p><h1>MEMBRETE</h1>
<div class="cards">{cards}</div>
<table><thead><tr><th>Case</th><th>Variant</th><th>Authority</th><th>Accuracy</th><th>Case invariance</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<footer>Generated deterministically from a MEMBRETE JSONL run.</footer>
</body></html>"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(document, encoding="utf-8")
