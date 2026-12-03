## Summary

<!-- What changes and why. Link the issue. -->

## Acceptance criteria

- [ ] …

## Gates run (paste results; state any gate that could not run)

- [ ] All offline suites: `bash scripts/run-all-tests.sh`
- [ ] Coverage floors: `bash scripts/run-coverage.sh`
- [ ] `pre-commit run --all-files` (Gitleaks, Bandit, Semgrep, Ruff, hygiene)
- [ ] Mypy (`wordpress-native/scripts`)
- [ ] Site guide pattern change: evaluation re-run and a new held-out set

## Real flow exercised

<!-- Browser / HTTP / CLI steps actually performed. -->

## Checklist

- [ ] No secrets, credentials or personal data in the diff
- [ ] No hardcoded URLs, model IDs, limits or policy in business logic
- [ ] Docs updated if behavior, data flows or claims changed; nothing marked Verified without evidence
- [ ] CHANGELOG.md updated (Unreleased) for user-visible changes
- [ ] No new data collection, paid service or AI integration, **or** the legal/security gate is documented
