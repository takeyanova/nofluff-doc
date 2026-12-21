"""Rule definitions for kernel-style, zero-fluff documentation checks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

Severity = Literal["error", "warning"]
Lang = Literal["en", "zh", "both"]


@dataclass(frozen=True)
class Rule:
    """Single regex-based documentation rule."""

    rule_id: str
    severity: Severity
    lang: Lang
    pattern: re.Pattern[str]
    message: str
    suggestion: str


def _compile_words(words: tuple[str, ...]) -> re.Pattern[str]:
    escaped = "|".join(re.escape(w) for w in words)
    return re.compile(rf"\b(?:{escaped})\b", re.IGNORECASE)


def _compile_phrases(phrases: tuple[str, ...]) -> re.Pattern[str]:
    escaped = "|".join(re.escape(p) for p in phrases)
    return re.compile(escaped, re.IGNORECASE)


EN_HYPE_WORDS: tuple[str, ...] = (
    "seamless",
    "seamlessly",
    "revolutionary",
    "revolutionize",
    "game-changing",
    "game-changer",
    "cutting-edge",
    "bleeding-edge",
    "blazing-fast",
    "blazingly",
    "supercharge",
    "supercharged",
    "effortless",
    "effortlessly",
    "unleash",
    "empower",
    "empowers",
    "empowering",
    "unlock",
    "next-generation",
    "next-gen",
    "world-class",
    "best-in-class",
    "enterprise-grade",
    "battle-tested",
    "magic",
    "magically",
    "awesome",
    "incredible",
    "amazing",
    "stunning",
    "groundbreaking",
    "transformative",
    "delve",
    "harness",
    "leverage",
    "robust",
    "holistic",
    "synergy",
    "elevate",
    "streamline",
    "ultimate",
)

EN_FILLER_PHRASES: tuple[str, ...] = (
    "in this section, we will",
    "in this section we will",
    "it is worth noting that",
    "it's worth noting that",
    "as we all know",
    "needless to say",
    "at the end of the day",
    "without further ado",
    "let's dive in",
    "let's get started",
    "happy coding",
    "hope this helps",
    "i hope this helps",
    "feel free to",
    "out of the box",
    "a breeze to",
    "simply run",
    "just simply",
)

ZH_HYPE_WORDS: tuple[str, ...] = (
    "无缝",
    "革命性",
    "颠覆性",
    "划时代",
    "开箱即用",
    "极致",
    "赋能",
    "抓手",
    "闭环",
    "降本增效",
    "史诗级",
    "炸裂",
    "神器",
    "丝滑",
    "轻松上手",
    "一键搞定",
    "全面升级",
    "超强",
    "极其强大",
    "强大而灵活",
    "优雅而强大",
    "新一代",
    "业界领先",
    "最佳实践",
)

ZH_FILLER_PHRASES: tuple[str, ...] = (
    "在本节中，我们将",
    "在本节中我们将",
    "在本章中，我们将",
    "接下来，让我们",
    "接下来让我们",
    "众所周知",
    "显而易见",
    "值得一提的是",
    "毫无疑问",
    "不难看出",
    "希望这对你有帮助",
    "希望这能帮到你",
    "祝你编码愉快",
    "随时欢迎",
    "话不多说",
    "让我们开始吧",
)

# Common decorative Unicode emoji ranges (avoids matching standard CJK/ASCII punctuation).
_EMOJI_PATTERN = re.compile(
    "["
    "\U0001f300-\U0001f5ff"  # symbols & pictographs
    "\U0001f600-\U0001f64f"  # emoticons
    "\U0001f680-\U0001f6ff"  # transport & map
    "\U0001f700-\U0001f77f"  # alchemical
    "\U0001f780-\U0001f7ff"  # geometric extended
    "\U0001f800-\U0001f8ff"  # supplemental arrows-C
    "\U0001f900-\U0001f9ff"  # supplemental symbols & pictographs
    "\U0001fa00-\U0001fa6f"  # chess symbols
    "\U0001fa70-\U0001faff"  # symbols extended-A
    "\u2600-\u26ff"  # misc symbols
    "\u2700-\u27bf"  # dingbats
    "]"
)

_EXCLAMATION_PATTERN = re.compile(r"[!！]")
_PLACEHOLDER_PATTERN = re.compile(
    r"\b(?:TODO|TBD|FIXME|XXX|lorem ipsum)\b",
    re.IGNORECASE,
)


RULES: tuple[Rule, ...] = (
    Rule(
        rule_id="NF001",
        severity="warning",
        lang="en",
        pattern=_compile_words(EN_HYPE_WORDS),
        message="Promotional or vague adjective/verb (AI hype).",
        suggestion="Replace with a measurable fact, specific behavior, or delete it.",
    ),
    Rule(
        rule_id="NF002",
        severity="warning",
        lang="en",
        pattern=_compile_phrases(EN_FILLER_PHRASES),
        message="Conversational filler phrase.",
        suggestion="State the action or fact directly without framing prose.",
    ),
    Rule(
        rule_id="NF003",
        severity="warning",
        lang="zh",
        pattern=_compile_phrases(ZH_HYPE_WORDS),
        message="营销或夸张用语（AI 废话）。",
        suggestion="删除修饰词，改为具体的行为、限制或可验证的指标。",
    ),
    Rule(
        rule_id="NF004",
        severity="warning",
        lang="zh",
        pattern=_compile_phrases(ZH_FILLER_PHRASES),
        message="口语化过渡或客套套话。",
        suggestion="直接写出操作步骤、前提条件或结论。",
    ),
    Rule(
        rule_id="NF005",
        severity="warning",
        lang="both",
        pattern=_EMOJI_PATTERN,
        message="Decorative emoji in technical documentation.",
        suggestion="Remove the emoji; use plain text headings or admonitions.",
    ),
    Rule(
        rule_id="NF006",
        severity="warning",
        lang="both",
        pattern=_EXCLAMATION_PATTERN,
        message="Exclamation mark in technical prose.",
        suggestion="Replace with a period (or Chinese '。').",
    ),
    Rule(
        rule_id="NF007",
        severity="error",
        lang="both",
        pattern=_PLACEHOLDER_PATTERN,
        message="Unresolved placeholder token.",
        suggestion="Complete the missing content or remove the placeholder before release.",
    ),
)
