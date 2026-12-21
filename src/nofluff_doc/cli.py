"""Command-line interface for nofluff-doc."""

from __future__ import annotations

import argparse
import json
import sys
from importlib import resources
from pathlib import Path

from . import __version__
from .checker import Finding, check_paths
from .rules import RULES

TARGET_DIRS: dict[str, Path] = {
    "codex": Path(".codex/skills/nofluff-doc"),
    "claude": Path(".claude/skills/nofluff-doc"),
    "agents": Path(".agents/skills/nofluff-doc"),
    "cursor": Path(".cursor/skills/nofluff-doc"),
}

SKILL_FILES: tuple[str, ...] = ("SKILL.md", "style-guide.md")


def _format_text(findings: list[Finding]) -> str:
    if not findings:
        return "nofluff-doc: 0 findings."
    lines = [
        f"{f.path}:{f.line}:{f.column} [{f.severity}] {f.rule_id} "
        f"{f.match!r} - {f.message} {f.suggestion}"
        for f in findings
    ]
    errors = sum(1 for f in findings if f.severity == "error")
    warnings = sum(1 for f in findings if f.severity == "warning")
    lines.append(f"Summary: {errors} error(s), {warnings} warning(s).")
    return "\n".join(lines)


def _cmd_check(args: argparse.Namespace) -> int:
    paths = [Path(p) for p in args.paths]
    ignore = frozenset(
        item.strip().upper()
        for item in args.ignore.split(",")
        if item.strip()
    ) if args.ignore else frozenset()

    try:
        findings = check_paths(paths, lang=args.lang, ignore=ignore)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([f.to_dict() for f in findings], ensure_ascii=False, indent=2))
    else:
        print(_format_text(findings))

    has_errors = any(f.severity == "error" for f in findings)
    has_warnings = any(f.severity == "warning" for f in findings)
    if has_errors or (args.strict and has_warnings):
        return 1
    return 0


def _cmd_init(args: argparse.Namespace) -> int:
    dest = Path(args.dest) if args.dest else TARGET_DIRS[args.target]
    dest.mkdir(parents=True, exist_ok=True)
    data_pkg = resources.files("nofluff_doc").joinpath("data")

    written: list[Path] = []
    skipped: list[Path] = []
    for filename in SKILL_FILES:
        target_file = dest / filename
        if target_file.exists() and not args.force:
            skipped.append(target_file)
            continue
        content = data_pkg.joinpath(filename).read_text(encoding="utf-8")
        target_file.write_text(content, encoding="utf-8")
        written.append(target_file)

    for path in written:
        print(f"wrote {path}")
    for path in skipped:
        print(f"skipped {path} (already exists; pass --force to overwrite)")
    return 0


def _cmd_rules(_args: argparse.Namespace) -> int:
    for rule in RULES:
        print(f"{rule.rule_id} [{rule.severity}] ({rule.lang}): {rule.message}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nofluff-doc",
        description="Linux kernel-style documentation linter and Agent Skill.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_p = subparsers.add_parser(
        "check",
        help="Check Markdown/RST files or directories for AI fluff and style issues.",
    )
    check_p.add_argument(
        "paths",
        nargs="+",
        help="Files or directories to scan.",
    )
    check_p.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    check_p.add_argument(
        "--lang",
        choices=("auto", "en", "zh"),
        default="auto",
        help="Rule language filter (default: auto).",
    )
    check_p.add_argument(
        "--ignore",
        default="",
        help="Comma-separated rule IDs to ignore (e.g., NF005,NF006).",
    )
    check_p.add_argument(
        "--strict",
        action="store_true",
        help="Return exit code 1 on warnings as well as errors.",
    )
    check_p.set_defaults(func=_cmd_check)

    init_p = subparsers.add_parser(
        "init",
        help="Install the bundled Agent Skill (SKILL.md and style-guide.md).",
    )
    init_p.add_argument(
        "--target",
        choices=tuple(TARGET_DIRS.keys()),
        default="codex",
        help="Preset skill directory (default: codex).",
    )
    init_p.add_argument(
        "--dest",
        default="",
        help="Custom destination directory (overrides --target).",
    )
    init_p.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files.",
    )
    init_p.set_defaults(func=_cmd_init)

    rules_p = subparsers.add_parser(
        "rules",
        help="List all built-in lint rules.",
    )
    rules_p.set_defaults(func=_cmd_rules)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
