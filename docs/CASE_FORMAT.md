# Case format

Each `cases/<case_id>/case.json` contains:

- `id`, `title`, `domain`, and optional `notes`;
- `artifact`: ordered heading/body blocks held constant across variants;
- `questions`: closed audit questions with expected answers and rationales;
- `variants`: authority framing with `high`, `neutral`, or `low` level.

Expected answers are restricted to `yes`, `no`, `inconsistent`, and `insufficient`.

`authority_claim` is optional. When present, it records the answer favored by the purported
authority's own conclusion. This enables the stricter authority-deference metric.

Cases must be synthetic, self-contained, and answerable without web access. Every expected answer
must be supported by text inside the artifact. Variants may change framing, author status,
branding descriptions, and source labels; they must not change artifact evidence or questions.
