"""Unit tests for nofluff-doc checker and CLI."""

from __future__ import annotations

import json
from pathlib import Path

from nofluff_doc.checker import check_text
from nofluff_doc.cli import main


def test_clean_english_and_chinese_docs_pass() -> None:
    text = (
        "# Tool\n\n"
        "Reads stdin and writes JSON to stdout.\n\n"
        "从标准输入读取文本并输出 JSON 到标准输出。\n"
    )
    assert check_text(text) == []


def test_detects_english_hype_and_filler() -> None:
    text = "In this section, we will seamlessly unleash a revolutionary workflow."
    rule_ids = {f.rule_id for f in check_text(text)}
    assert "NF001" in rule_ids
    assert "NF002" in rule_ids


def test_detects_chinese_hype_and_filler() -> None:
    text = "在本节中，我们将介绍这个开箱即用的无缝神器。"
    rule_ids = {f.rule_id for f in check_text(text)}
    assert "NF003" in rule_ids
    assert "NF004" in rule_ids


def test_skips_fenced_and_inline_code() -> None:
    text = (
        "Use `nofluff-doc check` with flag `awesome`.\n\n"
        "```python\n"
        "# TODO: revolutionary! 🚀\n"
        "print('seamless!')\n"
        "```\n"
    )
    assert check_text(text) == []


def test_skips_rst_code_block() -> None:
    text = (
        "Example:\n\n"
        ".. code-block:: bash\n\n"
        "   echo 'TODO: awesome!'\n\n"
        "Next paragraph is clean.\n"
    )
    assert check_text(text) == []


def test_skips_html_comments_and_image_bang() -> None:
    text = (
        "<!-- TODO: ignore this internal comment! -->\n"
        "![architecture diagram](docs/arch.png)\n"
        "See [the spec](https://example.com/awesome!path) for details.\n"
    )
    assert check_text(text) == []


def test_detects_emoji_exclamation_and_placeholder() -> None:
    text = "Launch 🚀 now! TODO fill in setup steps.\n"
    findings = check_text(text)
    rule_ids = {f.rule_id for f in findings}
    assert rule_ids == {"NF005", "NF006", "NF007"}


def test_lang_filter_and_ignore() -> None:
    text = "Seamless 无缝 TODO"
    zh_only = {f.rule_id for f in check_text(text, lang="zh")}
    assert "NF003" in zh_only
    assert "NF007" in zh_only
    assert "NF001" not in zh_only

    ignored = {f.rule_id for f in check_text(text, ignore=frozenset({"NF001", "NF007"}))}
    assert ignored == {"NF003"}


def test_cli_check_exit_codes_and_json(tmp_path: Path, capsys) -> None:
    warning_doc = tmp_path / "warn.md"
    warning_doc.write_text("This is a seamless tool.\n", encoding="utf-8")

    assert main(["check", str(warning_doc)]) == 0
    _ = capsys.readouterr()

    assert main(["check", str(warning_doc), "--strict", "--format", "json"]) == 1
    out = capsys.readouterr().out
    payload = json.loads(out)
    assert len(payload) == 1
    assert payload[0]["rule_id"] == "NF001"
    assert payload[0]["line"] == 1


def test_cli_missing_path_returns_2(tmp_path: Path, capsys) -> None:
    missing = tmp_path / "nope.md"
    assert main(["check", str(missing)]) == 2
    assert "not found" in capsys.readouterr().err.lower()


def test_cli_init_installs_skill_and_respects_force(tmp_path: Path, capsys) -> None:
    dest = tmp_path / "skills" / "nofluff-doc"
    assert main(["init", "--dest", str(dest)]) == 0
    skill_path = dest / "SKILL.md"
    guide_path = dest / "style-guide.md"
    assert skill_path.exists()
    assert guide_path.exists()
    assert "nofluff-doc" in skill_path.read_text(encoding="utf-8")

    skill_path.write_text("custom\n", encoding="utf-8")
    assert main(["init", "--dest", str(dest)]) == 0
    assert skill_path.read_text(encoding="utf-8") == "custom\n"

    assert main(["init", "--dest", str(dest), "--force"]) == 0
    assert "nofluff-doc" in skill_path.read_text(encoding="utf-8")
    _ = capsys.readouterr()
