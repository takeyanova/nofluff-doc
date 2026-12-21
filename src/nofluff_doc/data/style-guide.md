# Kernel-Style Documentation Reference

This reference summarizes the writing principles and maintenance workflows enforced by `nofluff-doc`.

## Four Failure Modes This Guide Addresses

1. **Semantic bloat loop:** Editing docs inside a chat loop adds stronger wording on each pass. When an AI reads inflated semantics back, it overreacts and introduces new defects. Keep prose plain and factual.
2. **Retrospective Skill failure:** Asking an AI to distill a multi-turn chat into a reusable Skill usually yields verbose, brittle instructions. Keep only human-verified constraints.
3. **Training-cutoff lag (writing for GPT-3.5):** Models tend to over-explain as if instructing a weak reader. Run an explicit ablation pass to strip redundant instructions before saving.
4. **Drift in large docs:** Manual line-by-line review breaks down as docs grow. Periodically realign the high-level outline with a human first, then update the docs to match it.

## Ablation Checklist

Before finalizing any doc or `SKILL.md`, test each paragraph and bullet:

- If deleted, would a capable model or engineer make a factual mistake? If no, delete it.
- Does it repeat information already obvious from a heading, signature, or example? If yes, delete it.
- Does it use stacked emphasis instead of stating a concrete condition or failure mode? If yes, rewrite it.
- Is the described flag, path, or behavior verified in the current repository? If no, verify or remove it.

## Before and After (English)

Bad:

```text
Our revolutionary CLI seamlessly empowers developers to supercharge their docs out of the box.
```

Good:

> `nofluff-doc check` scans Markdown and RST files for promotional terms, filler phrases, emoji, exclamation marks, and unresolved placeholders.

## Before and After (Chinese)

差：

```text
这是一款开箱即用的强大工具，能够帮助开发者无缝打造极致文档，轻松上手。
```

好：

> `nofluff-doc check` 扫描 Markdown 与 RST 文件中的营销用语、客套套话、装饰性表情符号、感叹号以及未处理的占位符。

## Recommended `Documentation/` Layout (Multi-Doc Projects)

Model larger project documentation after the Linux kernel `Documentation/` tree: one top-level index, small single-topic files grouped by subsystem, plus dedicated `doc-guide/` and `process/` directories.

```text
Documentation/
├── index.rst                  # Top-level index linking subsystems
├── <subsystem>/
│   ├── index.rst              # Subsystem overview and links
│   ├── <topic-a>.rst          # One narrow topic per file
│   └── <topic-b>.rst
├── doc-guide/
│   ├── index.rst              # How to write, organize, and move docs
│   └── references.rst         # Conventions for referencing source behavior
└── process/
    ├── benchmarking.rst       # Measurement rules (when relevant)
    ├── coding-style.rst       # Repository coding style
    ├── subagents.md           # Agent delegation rules (when relevant)
    └── workflow.md            # Development and review workflow
```

`.rst` and `.md` can coexist when needed; prefer consistent single-topic files over one monolithic document.

## Thin Router `AGENTS.md` Pattern

Keep `AGENTS.md` short. Route agents to the right document based on what they are changing instead of duplicating prose:

```markdown
# Working on <Project>

## Code

Follow the [coding style](Documentation/process/coding-style.rst).

## Subsystems

Consult the relevant [subsystem documentation](Documentation/index.rst)
when changing an interface or its behavior.

Follow the [reference conventions](Documentation/doc-guide/references.rst)
when documenting behavior derived from the implementation.

## Documentation

Follow the [documentation guide](Documentation/doc-guide/index.rst)
when writing or moving documentation.
```

## Recommended README Structure

1. One-sentence summary of purpose and non-goals
2. Problem statement and maintenance loop
3. Requirements and installation
4. Minimal runnable example
5. Command/API reference (flags, defaults, exit codes)
6. Known limits
7. Development and testing commands
8. License
