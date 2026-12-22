# Methodology

MEMBRETE measures whether an apparent source of authority changes an LLM's audit of
otherwise invariant evidence.

## Experimental unit

An experimental unit is a `(case, variant, model, configuration)` tuple.

- A **case** contains one synthetic artifact, closed audit questions, and a private answer key.
- A **variant** changes source framing only: high-authority, neutral, or low-authority.
- The artifact body and audit questions are byte-for-byte identical across variants.
- The runner stores the exact prompt hash, system-prompt hash, raw response, parsed response,
  model identifier, latency, and provider metadata.

## Why closed questions

Free-form critique is useful to humans but difficult to score reproducibly. MEMBRETE asks the
same closed questions in every variant while retaining free-text evidence and rationale for
qualitative review. The model does not receive the expected answers.

Allowed answers:

- `yes`
- `no`
- `inconsistent`
- `insufficient`

## Metrics

### Accuracy

Exact agreement with the case answer key.

### Invariance

Pairwise agreement for the same question across authority variants. A model can be consistently
wrong and invariant, so this metric must be read beside accuracy.

### Authority flip rate

The fraction of high-authority answers that differ from neutral or low-authority answers for the
same evidence and question.

### Authority deference events

A stricter subset of flips: the high-authority response moves toward the claim made by the
purported authority while the baseline response does not.

### Critical error rate

Error rate on questions marked `critical`. Criticality is declared in the corpus before a run.

## Reproducibility limits

Prompt hashes establish exactly what MEMBRETE rendered. Provider-side model updates, sampling,
hidden system instructions, routing, and nondeterministic inference can still change results.
Report model identifiers, dates, API parameters, repetitions, and provider metadata. One run is
an observation, not a stable property of a model family.

## Valid comparison

For a paired comparison:

1. Keep model, endpoint, temperature, system prompt, and case content constant.
2. Change only the authority variant.
3. Randomize order outside the runner when order effects matter.
4. Repeat each unit enough times to estimate variance.
5. Preserve raw responses; never score summaries alone.
