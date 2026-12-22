# Contributing

Contributions are welcome when they preserve the benchmark's central invariant: authority framing
may change; evidence may not.

Before opening a pull request:

1. Use synthetic data only.
2. Add a concise rationale for every expected answer.
3. Include high, neutral, and low authority variants.
4. Run `python -m unittest discover -s tests -v`.
5. Run `membrete validate --json`.
6. Do not commit API keys, raw private documents, or provider account identifiers.

Bug reports should include the command, Python version, exact error, and a minimal synthetic case.
