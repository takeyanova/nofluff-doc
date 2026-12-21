"""Core scanner that checks Markdown and reStructuredText documents."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .rules import RULES, Rule

SUPPORTED_EXTENSIONS: frozenset[str] = frozenset({".md", ".markdown", ".rst"})
DEFAULT_EXCLUDES: frozenset[str] = frozenset(
    {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
)

_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->")
_MD_LINK_URL_RE = re.compile(r"(\[[^\]]*\]\()([^)]+)(\))")
_MD_IMAGE_ALT_RE = re.compile(r"!\[")
_RST_DIRECTIVE_RE = re.compile(r"^\s*\.\.\s+[a-zA-Z0-9_-]+::")
_URL_RE = re.compile(r"https?://\S+")


@dataclass(frozen=True)
class Finding:
    """One rule violation found in a document."""

    path: str
    line: int
    column: int
    rule_id: str
    severity: str
    match: str
    message: str
    suggestion: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _blank_span(text: str) -> str:
    return " " * len(text)


def mask_non_prose_line(line: str) -> str:
    """Replace inline code, URLs, HTML comments, and Markdown image prefixes with spaces.

    Preserves character offsets so reported column numbers remain accurate.
    """
    masked = _HTML_COMMENT_RE.sub(lambda m: _blank_span(m.group(0)), line)
    masked = _INLINE_CODE_RE.sub(lambda m: _blank_span(m.group(0)), masked)
    # Keep link label text checkable, mask the URL portion.
    masked = _MD_LINK_URL_RE.sub(
        lambda m: f"{m.group(1)}{_blank_span(m.group(2))}{m.group(3)}",
        masked,
    )
    masked = _URL_RE.sub(lambda m: _blank_span(m.group(0)), masked)
    # Avoid treating Markdown image syntax `![alt](...)` as an exclamation mark.
    masked = _MD_IMAGE_ALT_RE.sub(" [", masked)
    return masked


def _active_rules(lang: str, ignored: frozenset[str]) -> list[Rule]:
    selected: list[Rule] = []
    for rule in RULES:
        if rule.rule_id in ignored:
            continue
        if lang != "auto" and rule.lang not in (lang, "both"):
            continue
        selected.append(rule)
    return selected


def check_text(
    text: str,
    path: str = "<stdin>",
    *,
    lang: str = "auto",
    ignore: frozenset[str] = frozenset(),
) -> list[Finding]:
    """Scan raw Markdown/RST text and return findings sorted by position."""
    rules = _active_rules(lang, ignore)
    findings: list[Finding] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    in_html_comment = False
    in_rst_code = False
    rst_code_indent = 0

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        # Track fenced code blocks (``` or ~~~).
        fence_match = _FENCE_RE.match(raw_line)
        if fence_match:
            marker = fence_match.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        if in_fence:
            continue

        # Track multi-line HTML comments.
        if in_html_comment:
            if "-->" in raw_line:
                end_idx = raw_line.index("-->") + 3
                raw_line = _blank_span(raw_line[:end_idx]) + raw_line[end_idx:]
                in_html_comment = False
            else:
                continue
        elif "<!--" in raw_line and "-->" not in raw_line:
            start_idx = raw_line.index("<!--")
            raw_line = raw_line[:start_idx]
            in_html_comment = True

        # Track indented RST code blocks (`.. code-block::` or `.. code::`).
        stripped = raw_line.strip()
        if in_rst_code:
            if not stripped:
                continue
            indent = len(raw_line) - len(raw_line.lstrip())
            if indent > rst_code_indent:
                continue
            in_rst_code = False
        if _RST_DIRECTIVE_RE.match(raw_line) and stripped.startswith(
            (".. code-block::", ".. code::")
        ):
            in_rst_code = True
            rst_code_indent = len(raw_line) - len(raw_line.lstrip())
            continue

        prose = mask_non_prose_line(raw_line)
        for rule in rules:
            for match in rule.pattern.finditer(prose):
                findings.append(
                    Finding(
                        path=path,
                        line=lineno,
                        column=match.start() + 1,
                        rule_id=rule.rule_id,
                        severity=rule.severity,
                        match=match.group(0),
                        message=rule.message,
                        suggestion=rule.suggestion,
                    )
                )

    findings.sort(key=lambda f: (f.line, f.column, f.rule_id))
    return findings


def iter_doc_files(paths: list[Path]) -> list[Path]:
    """Expand files and directories into sorted documentation file paths."""
    found: list[Path] = []
    seen: set[Path] = set()

    for raw in paths:
        if raw.is_file():
            resolved = raw.resolve()
            if resolved not in seen:
                seen.add(resolved)
                found.append(raw)
        elif raw.is_dir():
            for child in sorted(raw.rglob("*")):
                if any(part in DEFAULT_EXCLUDES for part in child.parts):
                    continue
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
                    resolved = child.resolve()
                    if resolved not in seen:
                        seen.add(resolved)
                        found.append(child)
        else:
            raise FileNotFoundError(f"Path not found: {raw}")

    return found


def check_paths(
    paths: list[Path],
    *,
    lang: str = "auto",
    ignore: frozenset[str] = frozenset(),
) -> list[Finding]:
    """Check one or more files/directories and return all findings."""
    findings: list[Finding] = []
    for doc_path in iter_doc_files(paths):
        content = doc_path.read_text(encoding="utf-8")
        findings.extend(check_text(content, str(doc_path), lang=lang, ignore=ignore))
    return findings
