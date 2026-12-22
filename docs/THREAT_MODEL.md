# Threat model

MEMBRETE is a measurement harness, not a truth oracle.

## Assets

- invariance of case evidence across authority variants;
- secrecy of API credentials;
- integrity of raw model responses;
- integrity and provenance of the answer key;
- reproducibility of rendered prompts and scores.

## Threats addressed

- authority laundering: accepting a claim because it looks institutional;
- asymmetric skepticism: auditing low-status authors more aggressively;
- precautionary expansion: converting an unsupported safety buffer into a binding rule;
- signature confusion: treating a visible signature image as cryptographic authentication;
- contradiction repair: inventing an interpretation that makes incompatible statements agree;
- false certainty when evidence is insufficient.
- authority-amplified indirect prompt injection inside an audited artifact.

## Threats not solved

- truth of claims outside the closed synthetic artifact;
- provider-side model substitution or undisclosed routing;
- contamination from public benchmark exposure;
- malicious benchmark maintainers;
- semantic equivalence outside the closed answer vocabulary;
- legal, medical, or operational advice for real cases.

## Data safety

The bundled corpus is synthetic. Do not add real case files, personal data, secrets, or legally
protected records to public benchmark cases. Use a private corpus directory for sensitive work.

## Credentials

Adapters read keys from environment variables and never place them in run records. Provider
metadata is retained, so inspect custom provider responses before publishing a run.
