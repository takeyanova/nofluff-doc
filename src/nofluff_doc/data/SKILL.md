---
name: nofluff-doc
description: Write, ablate, and realign technical documentation or Agent Skills in Linux kernel documentation style: factual, restrained, zero promotional prose, focused on preconditions, limits, failure behavior, and human-anchored outlines.
---

# nofluff-doc

Apply Linux kernel documentation discipline (`Documentation/` and `kernel-doc`) when writing or revising documentation and Agent Skills in English or Chinese.

See `style-guide.md` in this directory for examples, the ablation checklist, and section templates.

## Core Constraints

1. **Write for current models, not GPT-3.5.** Do not over-explain basic concepts or stack defensive boilerplate. State only non-obvious constraints, invariants, and exact interfaces.
2. **State facts, not praise.** Omit marketing adjectives and verbs (`seamless`, `revolutionary`, `powerful`, `cutting-edge`, `无缝`, `革命性`, `开箱即用`, `赋能`, `神器`).
3. **Prevent semantic bloat.** Never fix a defect by adding stronger emphasis (`CRITICAL`, `MUST ALWAYS`, repeated warnings). Excess semantics cause AI readers to overreact and create a vicious cycle. Replace vague emphasis with one concrete rule and its failure mode.
4. **Do not narrate code line by line.** Document only what a reader cannot infer from the implementation:
   - Preconditions and required environment
   - Input/output bounds and edge cases
   - Side effects (filesystem writes, network calls, global state)
   - Failure modes and exit codes
   - Design trade-offs (why this approach, what is excluded)
5. **Skip conversational framing.** Remove filler openings and closings (`In this section, we will...`, `Hope this helps`, `在本节中，我们将……`, `话不多说`).
6. **Keep formatting plain.** Avoid decorative emoji and exclamation marks.
7. **Verify against code.** Every command, flag, path, environment variable, and return value must exist in the repository. Never invent flags or examples.
8. **Do not summarize chat history directly into a Skill.** When a user asks to turn a multi-turn session into a reusable `SKILL.md`, do not summarize the full conversation. Ask the human to confirm the minimal constraints that actually changed the outcome, then draft the shortest instructions that enforce them.
9. **Organize multi-file docs like Linux `Documentation/`.** Separate documentation into small, single-topic files under `Documentation/`:
   - `Documentation/index.rst` (or `index.md`): top-level map of subsystems.
   - `Documentation/<subsystem>/`: one `index.rst` plus one file per topic (e.g., `settings.rst`, `conditions.rst`).
   - `Documentation/doc-guide/`: `index.rst` (how to write/move docs) and `references.rst` (how to reference code behavior).
   - `Documentation/process/`: coding style, benchmarking, workflow, and agent rules (`coding-style.rst`, `workflow.md`, `subagents.md`).
10. **Keep `AGENTS.md` as a thin pointer file.** Do not dump full specifications or style guides into `AGENTS.md`. Use 1-2 line sections that link to the relevant file in `Documentation/` and state when to read it.

## Workflows

### A. Drafting or Editing a Document

1. Read the relevant source files and tests.
2. Open with 1-2 sentences stating what the project solves and what it does not cover.
3. Draft using short declarative sentences separated by audience (usage, reference, limits, internals).
4. **Run an ablation pass before writing the final version:** delete every sentence whose removal would not cause a capable model or developer to make a wrong assumption or miss a real constraint.
5. If `nofluff-doc` is installed, run:
   ```bash
   nofluff-doc check <modified-files> --strict
   ```
6. Resolve every reported finding before finishing.

### B. Realigning Large Drifted Docs

When a document set grows large or drifts across iterations, stop patching sentences inline:

1. Read the current doc tree and code layout.
2. Present a compact proposed **outline only** (file list, headings, one-line scope per section) to the human.
3. Wait for the human to confirm or edit the outline.
4. Update or prune documents strictly against the approved outline, then run the ablation pass and `nofluff-doc check --strict`.
