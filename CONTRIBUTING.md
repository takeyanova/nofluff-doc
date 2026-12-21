# Contributing

## Scope

Accepted changes for v0.x:

- False-positive fixes in `src/nofluff_doc/checker.py` or `src/nofluff_doc/rules.py`
- High-signal bilingual rule additions with test cases
- Documentation clarifications and bundled skill updates

Keep pull requests small and focused on one change.

## AI-Assisted Contributions

AI-assisted pull requests are accepted under these conditions:

1. You have read and can explain every line in your diff.
2. You note AI assistance briefly in the pull request description when it produced substantial code.
3. All checks below pass locally before submission.

## Local Checks

```bash
pytest
ruff check src tests
nofluff-doc check README.md README.zh-CN.md AGENTS.md CONTRIBUTING.md src/nofluff_doc/data --strict
```

## Reporting Rules Issues

When reporting a false positive or missed phrase, include:

- The exact input line (Markdown or RST)
- The rule ID reported (or expected)
- Why the current result is wrong
