"""Detects common sensitive-data patterns and can redact matched values."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from config.security_config import SENSITIVE_PATTERNS


@dataclass(frozen=True)
class SensitiveFinding:
    detected: bool
    categories: tuple[str, ...]
    counts: dict[str, int]


class SensitiveDataScanner:
    def __init__(self, extra_patterns: dict[str, str] | None = None):
        patterns = dict(SENSITIVE_PATTERNS)
        if extra_patterns:
            patterns.update(extra_patterns)
        self._patterns = {name: re.compile(pattern) for name, pattern in patterns.items()}

    def scan(self, text: str) -> SensitiveFinding:
        counts = {name: len(pattern.findall(text or "")) for name, pattern in self._patterns.items()}
        counts = {name: count for name, count in counts.items() if count}
        return SensitiveFinding(bool(counts), tuple(sorted(counts)), counts)

    def redact(self, text: str, categories: Iterable[str] | None = None) -> str:
        selected = set(categories) if categories is not None else set(self._patterns)
        redacted = text
        for name, pattern in self._patterns.items():
            if name in selected:
                redacted = pattern.sub(f"[REDACTED:{name.upper()}]", redacted)
        return redacted
