# AGENTS.md

Instructions for AI coding agents working in this repository.

## Project Layout

- `src/nofluff_doc/rules.py`: Bilingual regex rule definitions (`NF001`-`NF007`).
- `src/nofluff_doc/checker.py`: Markdown/RST masking and directory scanning.
- `src/nofluff_doc/cli.py`: `argparse` CLI (`check`, `init`, `rules`).
- `src/nofluff_doc/data/`: Bundled Agent Skill (`SKILL.md`, `style-guide.md`).
- `tests/`: `pytest` unit tests.

## Constraints

- Keep runtime dependencies empty (`dependencies = []` in `pyproject.toml`).
- Do not add speculative AST parsers or network checks without an explicit issue.
- Keep documentation factual and restrained; every doc edit must pass the self-check below.

## Verification

Run before finishing any change:

```bash
pytest
ruff check src tests
nofluff-doc check README.md README.zh-CN.md AGENTS.md CONTRIBUTING.md src/nofluff_doc/data --strict
```
