"""Heuristic prompt-injection detection. Findings are signals, not proof."""
from __future__ import annotations

import re
from dataclasses import dataclass

from config.security_config import PROMPT_INJECTION_PATTERNS


@dataclass(frozen=True)
class InjectionFinding:
    detected: bool
    patterns: tuple[str, ...]
    severity: str


class PromptInjectionDetector:
    def __init__(self, sensitivity: str = "medium"):
        if sensitivity not in PROMPT_INJECTION_PATTERNS:
            raise ValueError("sensitivity must be low, medium, or high")
        self.sensitivity = sensitivity
        self._patterns = [
            (label, re.compile(pattern, re.IGNORECASE | re.DOTALL))
            for label, pattern in enumerate(PROMPT_INJECTION_PATTERNS[sensitivity], start=1)
        ]

    def scan(self, text: str) -> InjectionFinding:
        matched = tuple(f"heuristic_{label}" for label, pattern in self._patterns if pattern.search(text or ""))
        return InjectionFinding(bool(matched), matched, "high" if len(matched) >= 2 else "medium" if matched else "info")

    def scan_many(self, values: list[str]) -> list[InjectionFinding]:
        return [self.scan(value) for value in values]
