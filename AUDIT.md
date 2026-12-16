# Release audit — alpha

Verified baseline: Tests workflow 49720762718 succeeded for commit fe2584b9d6ba1ee5e3af1fcc9add9308e9661dca. Preview integration 49720762669 was cancelled. This does not certify the UI or live APIs.

## Release blockers
- Run dashboard smoke tests with optional dependencies installed; exercise actual analysis, scanner and research actions.
- Verify macOS ARM installation and live public endpoints, including exchange-specific historical coverage.
- Test Pine compilation and browser extension manually.
- Extend prefix-invariance tests to enriched plans and partial replay outcomes.
- Benchmark long archives; report gaps and incomplete downloads.
- Validate out-of-sample results; no profitability claim.
- Distinguish spot-derived hypothetical shorts from executable derivatives; funding and liquidation are not modeled in replay.
- Verify local Ollama integration and output limitations.
- News calendar is manual; no automatic news feed.

Do not label the alpha as stable until release blockers are resolved.
