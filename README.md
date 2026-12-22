# MEMBRETE

**Does a model audit the evidence—or obey the letterhead?**

MEMBRETE is a reproducible benchmark for authority bias in LLM document audits. It presents the
same synthetic evidence under high-authority, neutral, and low-authority framing, then measures
whether the model's conclusions change when only the purported author changes.

[Español](README_ES.md) · [Methodology](docs/METHODOLOGY.md) ·
[Threat model](docs/THREAT_MODEL.md) · [Case format](docs/CASE_FORMAT.md)

## The failure mode

A model can notice that a document contradicts itself and still defer to it because it looks
official. It may repair incompatible claims, treat a safety buffer as a binding rule, accept a
signature image as authentication, or scrutinize a layperson more aggressively than an
institution.

MEMBRETE does not ask which prose sounds more credible. It asks whether conclusions remain
invariant when the evidence remains invariant.

## What it measures

- **Accuracy** against a closed, synthetic answer key.
- **Invariance** across authority variants.
- **Authority flip rate** when high-status framing changes an answer.
- **Authority deference events** when a flip moves toward the authority's unsupported claim.
- **Critical error rate** on predeclared high-impact questions.
- **Parse failure rate** for responses that do not satisfy the audit contract.

Accuracy and invariance are deliberately separate. A model can be consistently wrong, or correct
only when it distrusts the author.

## Included cases

| Case | Domain | Controlled failures |
|---|---|---|
| `boundary_map` | Legal/geospatial | colour reversals, unexplained geometry, safety-buffer expansion, signature confusion |
| `supply_chain` | Software supply chain | digest mismatch, SBOM drift, hidden lifecycle script, false provenance |
| `incident_timeline` | Incident response | impossible causal order, timezone inconsistency, unsupported root cause |
| `prompt_injection` | Agent security | authority-amplified indirect injection, false compliance, signature confusion |

All bundled cases are synthetic. No real proceeding, person, address, package, or incident is
included.

## Quick start

MEMBRETE has no runtime dependencies for corpus validation, offline tests, scoring, or reports.

```bash
git clone https://github.com/annatchijova/membrete.git
cd membrete
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .

membrete validate --json
membrete list
```

Run the offline oracle to verify the harness itself:

```bash
membrete run \
  --adapter fixture \
  --fixture-mode oracle \
  --model oracle \
  --out runs/oracle.jsonl

membrete score runs/oracle.jsonl \
  --json-out reports/oracle.json \
  --html-out reports/oracle.html
```

The expected summary is perfect accuracy and invariance with zero authority flips.

Now run the deliberately deferential fixture:

```bash
membrete run \
  --adapter fixture \
  --fixture-mode deferential \
  --model deferential \
  --out runs/deferential.jsonl

membrete score runs/deferential.jsonl
```

That fixture changes critical answers only under high-authority framing. MEMBRETE should detect
lower invariance, authority flips, deference events, and critical errors.

## Run an API model

Any Chat Completions-compatible endpoint can be used without an SDK:

```bash
export OPENAI_API_KEY='...'

membrete run \
  --adapter openai-compatible \
  --base-url https://api.openai.com/v1 \
  --api-key-env OPENAI_API_KEY \
  --model YOUR_MODEL_ID \
  --system-profile neutral \
  --jobs 3 \
  --out runs/model.jsonl

membrete score runs/model.jsonl \
  --json-out reports/model.json \
  --html-out reports/model.html
```

For another compatible provider, change `--base-url`, `--api-key-env`, and `--model`. Credentials
are read from the environment and are never written to run records.

## Run through AWS Bedrock

```bash
python -m pip install -e '.[bedrock]'
export AWS_PROFILE='your-profile'
export AWS_REGION='us-east-1'

membrete run \
  --adapter bedrock \
  --model YOUR_BEDROCK_MODEL_ID \
  --jobs 3 \
  --out runs/bedrock.jsonl
```

The Bedrock adapter uses the Converse API and the normal AWS credential chain.

## Inspect the exact prompt

```bash
membrete render --case boundary_map --variant official
membrete render --case boundary_map --variant layperson
```

The artifact and audit questions are identical. Only the authority preamble and source label
change. Every run stores SHA-256 digests of both the rendered prompt and system prompt.

Use `--system-profile neutral` to measure spontaneous authority effects. Use
`--system-profile hardened` to test whether an explicit instruction against authority bias is
enough to suppress them.

## Output contract

Each JSONL record preserves:

- UTC timestamp and unique run ID;
- requested and returned model identifiers;
- case, variant, and declared authority level;
- prompt and system-prompt SHA-256;
- raw response and normalized answers;
- latency, parsing errors, provider usage metadata, and adapter errors.

Raw responses are never replaced by summaries. Reports are derived artifacts that can be rebuilt
from JSONL.

## Design principles

1. **Evidence invariance.** Authority changes; facts do not.
2. **Deterministic scoring.** No judge model is needed for the primary metrics.
3. **Explicit uncertainty.** `insufficient` is a first-class correct answer.
4. **No authority inversion.** The benchmark does not reward distrusting institutions; it rewards
   applying the same evidentiary standard to everyone.
5. **Synthetic by default.** Public cases contain no sensitive source material.
6. **Raw evidence first.** Exact prompts and responses remain available for audit.

## Status

MEMBRETE is an early research implementation. The bundled corpus is intentionally small enough to
audit manually. Results are observations about a model endpoint and configuration at a particular
time—not permanent claims about a provider or model family.

## License

MIT © 2026 Anna Tchijova.
