<div align="center">

<h1>nofluff-doc</h1>

<p><em>Linux kernel-style documentation linter and Agent Skill that stops AI semantic bloat.</em></p>

<p>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-zero-2ea44f?style=flat-square" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/rules-NF001--NF007-4b5563?style=flat-square" alt="Rules NF001-NF007">
  <img src="https://img.shields.io/badge/lang-EN%20%7C%20ZH-0969da?style=flat-square" alt="Languages EN and ZH">
  <img src="https://img.shields.io/badge/license-MIT-informational?style=flat-square" alt="MIT License">
</p>

<p>
  <a href="#why-nofluff-doc">Why</a> ·
  <a href="#features">Features</a> ·
  <a href="#getting-started">Getting Started</a> ·
  <a href="#cli-reference">CLI Reference</a> ·
  <a href="#agent-skill">Agent Skill</a> ·
  <a href="README.zh-CN.md">中文文档</a>
</p>

</div>

---

`nofluff-doc` enforces Linux kernel documentation discipline (`Documentation/` and `kernel-doc`) for AI-assisted projects. It ships as two pieces: a zero-dependency Python linter for English and Chinese Markdown/RST files, and a bundled Agent Skill (`SKILL.md`) covering ablation passes and outline realignment.

It checks prose only. It does not parse source ASTs, check external URLs, or validate CLI flags against implementation code.

## Table of Contents

<details>
<summary>Expand contents</summary>

1. [Why `nofluff-doc`](#why-nofluff-doc)
2. [Features](#features)
3. [Project Structure](#project-structure)
4. [Getting Started](#getting-started)
5. [CLI Reference](#cli-reference)
6. [Built-in Rules](#built-in-rules)
7. [Agent Skill](#agent-skill)
8. [Skipping Non-Prose Content](#skipping-non-prose-content)
9. [Known Limits](#known-limits)
10. [Development](#development)
11. [Roadmap](#roadmap)
12. [Contributing](#contributing)
13. [License](#license)

</details>

---

## Why `nofluff-doc`

No AI model maintains good documentation or plans on its own — including frontier models such as Opus 5.5, Astra 6.3, and Carbon. Four concrete failure modes keep repeating in practice:

| Failure Mode | What Happens | What To Do Instead |
| :--- | :--- | :--- |
| **Semantic bloat loop** | Editing docs purely inside chat adds stronger wording on every pass. When an AI reads inflated semantics back, it overreacts and produces more defects, creating a vicious cycle (especially severe in scripts and prose). | Keep humans in charge of the document structure. Strip promotional and excessive wording with `nofluff-doc check`. |
| **Unusable retrospective Skills** | After several rounds of fixes, manually asking an AI to turn the conversation and final output into a reusable one-shot Skill produces nearly unusable instructions. AI does not know which minimal prompt makes it work well. | Do not rely on one-shot chat summaries when authoring a Skill. Keep only human-verified constraints that changed the result. |
| **Training-cutoff lag (writing for GPT-3.5)** | Models are conditioned on older docs and prompts written for weaker models like GPT-3.5. They do not realize how capable today's models are, so they over-explain and over-constrain. | Constrain the model and run an explicit **ablation pass** before finalizing any doc or Skill to delete redundant instructions. |
| **Drift in large projects** | Small tasks rarely drift, but large documentation trees diverge over time and manual line-by-line review becomes unrealistic. | Periodically realign the high-level **outline** with a human first, then let the AI update drifted files against that approved outline. |

```mermaid
flowchart LR
    subgraph Bad["Chat-only loop (degrades)"]
        direction LR
        A["AI edits doc"] --> B["Over-specified semantics"]
        B --> C["AI overreacts on next read"]
        C --> D["More defects"]
        D --> A
    end

    subgraph Good["Human-anchored loop (stable)"]
        direction LR
        E["Human aligns outline"] --> F["AI drafts factual prose"]
        F --> G["Ablation pass deletes redundancy"]
        G --> H["nofluff-doc check --strict"]
    end
```

### Why Linux Kernel Style

A practical baseline that works well in practice is instructing AI to write in **Linux kernel documentation style** (`Documentation/` and `kernel-doc`): factual, restrained, short declarative sentences, and zero promotional framing. The same style applies directly to **`AGENTS.md`**: keeping agent instructions as terse and constraint-focused as kernel docs reduces overreaction and drift.

---

## Features

| Component | Description |
| :--- | :--- |
| **Bilingual Linter (`NF001`–`NF007`)** | Flags English and Chinese promotional terms, conversational filler, decorative emoji, exclamation marks, and unresolved placeholders. |
| **Syntax-Aware Masking** | Skips fenced code blocks, inline code, HTML comments, RST code blocks, URLs, and Markdown image prefixes to keep false positives low. |
| **Machine-Readable Output** | Emits plain text (`path:line:col`) or structured JSON (`--format json`) with predictable CI exit codes (`0`, `1`, `2`). |
| **Bundled Agent Skill** | Ships `SKILL.md` and `style-guide.md` implementing kernel-style rules, ablation checklist, and outline-first realignment. |
| **One-Command Skill Install** | `nofluff-doc init` copies the Skill into `.codex/skills/`, `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or a custom `--dest`. |
| **Zero Runtime Dependencies** | Built strictly on the Python >= 3.10 standard library. |

---

## Project Structure

```text
nofluff-doc/
├── .github/workflows/ci.yml        # pytest, ruff, and doc self-check
├── src/nofluff_doc/
│   ├── __init__.py
│   ├── checker.py                  # Masking and file/directory scanner
│   ├── cli.py                      # argparse CLI (check, init, rules)
│   ├── rules.py                    # NF001-NF007 bilingual regex rules
│   └── data/
│       ├── SKILL.md                # Bundled Agent Skill
│       └── style-guide.md          # Kernel-style guide and ablation checklist
├── tests/test_checker.py
├── AGENTS.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── README.md
└── README.zh-CN.md
```

---

## Getting Started

### Prerequisites

- Python >= 3.10

### Installation

Install locally as a CLI tool with `uv` (recommended):

```bash
uv tool install --editable .
```

Or with `pip`:

```bash
pip install .
```

For development (includes `pytest` and `ruff`):

```bash
pip install -e ".[dev]"
```

### Quick Usage

```bash
# Check files or directories
nofluff-doc check README.md docs/

# Fail CI on warnings as well as errors
nofluff-doc check docs/ --strict

# Install the Agent Skill into a project
nofluff-doc init --target codex
```

---

## CLI Reference

### `nofluff-doc check <paths...>`

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--format` | `text` | Output format: `text` or `json`. |
| `--lang` | `auto` | Rule language filter: `auto`, `en`, or `zh`. |
| `--ignore` | `` | Comma-separated rule IDs to skip (for example `NF005,NF006`). |
| `--strict` | off | Exit with code `1` on warnings as well as errors. |

Exit codes:

- `0`: No errors (and no warnings when `--strict` is set).
- `1`: One or more errors found, or warnings found with `--strict`.
- `2`: A provided path does not exist.

### `nofluff-doc init`

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--target` | `codex` | Preset directory: `codex`, `claude`, `agents`, or `cursor`. |
| `--dest` | `` | Custom destination directory (overrides `--target`). |
| `--force` | off | Overwrite existing `SKILL.md` and `style-guide.md`. |

Preset mappings:

- `codex` -> `.codex/skills/nofluff-doc`
- `claude` -> `.claude/skills/nofluff-doc`
- `agents` -> `.agents/skills/nofluff-doc`
- `cursor` -> `.cursor/skills/nofluff-doc`

### `nofluff-doc rules`

Prints every active rule ID, severity, language scope, and summary.

---

## Built-in Rules

| Rule ID | Severity | Language | What It Flags |
| :--- | :--- | :--- | :--- |
| `NF001` | warning | `en` | Promotional or vague English adjectives/verbs (e.g., `seamless`, `revolutionary`). |
| `NF002` | warning | `en` | Conversational English filler phrases (e.g., `in this section, we will`, `hope this helps`). |
| `NF003` | warning | `zh` | Promotional or exaggerated Chinese phrases (e.g., `无缝`, `开箱即用`, `赋能`). |
| `NF004` | warning | `zh` | Conversational Chinese filler phrases (e.g., `在本节中，我们将`, `话不多说`). |
| `NF005` | warning | `both` | Decorative Unicode emoji. |
| `NF006` | warning | `both` | Exclamation marks (`!` and `！`). |
| `NF007` | error | `both` | Unresolved placeholders (`TODO`, `TBD`, `FIXME`, `XXX`, `lorem ipsum`). |

---

## Agent Skill

The bundled Skill (`src/nofluff_doc/data/SKILL.md`) uses on-demand loading: it activates when you ask an agent to write, edit, or review docs (`README.md`, `AGENTS.md`, specs, or `SKILL.md`), not automatically at the end of every coding task.

It instructs coding agents to:

1. Write for current capable models rather than GPT-3.5-era over-explanation.
2. State facts, preconditions, bounds, side effects, and exit codes instead of praise or line-by-line narration.
3. Run an **ablation pass** before saving any doc or Skill to delete every redundant sentence.
4. Refuse to turn raw chat history into a reusable Skill on request without human confirmation of minimal constraints.
5. For large drifted doc sets, stop patching inline: align a compact outline with the human first, then revise files against it.

Install globally for Antigravity:

```bash
nofluff-doc init --dest "$HOME/.gemini/config/skills/nofluff-doc"
```

### Usage Scenarios

| Scenario | Recommended Workflow |
| :--- | :--- |
| **New project kickoff** | Run `/grill-me` (or short Q&A) to lock down design decisions first, then ask the AI to draft `README.md`, spec, or `AGENTS.md` with `nofluff-doc`. |
| **After rough/voice prompting and corrections** | Once an exploratory session reaches a good result, list the few corrections that actually mattered, confirm them yourself, and let `nofluff-doc` write a clean handoff doc for future sessions or rebuilds (skip raw chat summaries). |
| **Large docs drifting over time** | Ask the AI for a compact outline only, edit and approve it yourself, then let the AI reconcile drifted files against the approved outline and run `nofluff-doc check --strict`. |
| **PR / CI gate** | Run `nofluff-doc check docs/ --strict` locally or in GitHub Actions to block promotional wording, emoji, exclamation marks, and unresolved placeholders. |

Example prompts:

```text
# After aligning design with /grill-me
Use nofluff-doc to write a concise README.md and AGENTS.md from our agreed decisions.

# After iterating from rough voice notes and correcting direction
Use nofluff-doc to record only the constraints and design decisions that worked,
ablate redundant rules, and write docs/handoff.md. First list the constraints for my confirmation.
```

Optional hard rule in a project's `AGENTS.md`:

```markdown
When creating or modifying docs, apply the `nofluff-doc` skill and run `nofluff-doc check <modified-files> --strict`.
```

---

## Skipping Non-Prose Content

The scanner automatically masks or skips:

- Fenced code blocks (```` ``` ```` and `~~~`)
- Inline code spans (`` `...` ``)
- HTML comments (`<!-- ... -->`)
- Indented reStructuredText `.. code-block::` and `.. code::` blocks
- URLs and Markdown link targets (link labels remain checked)
- The `!` prefix in Markdown image syntax (`![alt](path)`)

---

## Known Limits

- Rule matching is regex-based. A term flagged by `NF001` or `NF003` may be valid in a literal technical context; pass `--ignore` or rephrase when that happens.
- Multi-line inline code spans and RST indented blocks without directives are not parsed as AST nodes.
- Directory scans process `.md`, `.markdown`, and `.rst` files only.

---

## Development

```bash
pytest
ruff check src tests
nofluff-doc check README.md README.zh-CN.md AGENTS.md CONTRIBUTING.md src/nofluff_doc/data --strict
```

---

## Roadmap

- Optional config file (`pyproject.toml` `[tool.nofluff-doc]` section) for per-repo ignores and custom terms.
- Outline diff helper to compare a Markdown heading tree against a human-approved outline file.
- Local broken-link check for relative Markdown links.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Small, single-purpose pull requests with passing local checks are accepted.

## License

MIT. See [LICENSE](LICENSE).
