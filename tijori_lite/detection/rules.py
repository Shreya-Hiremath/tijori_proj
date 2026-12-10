"""Regex + validator + context-keyword detector implementing the frozen contract."""

from __future__ import annotations

from tijori_lite.contracts import Detector, Finding


class RuleDetector(Detector):
    """Rule-based detector for structured entity types.

    Scaffold only: ``detect`` is not implemented yet. Findings will carry
    character offsets and a score only; the matched text is never stored.
    """

    def detect(self, text: str) -> list[Finding]:
        """Return findings for ``text``.

        Raises ``DetectorError`` on any internal failure. The exception message
        must never contain the matched text.
        """
        raise NotImplementedError("RuleDetector.detect is not implemented yet")
