"""Tijori Lite detection package.

Public API:
    build_detector(*, neural: bool = False) -> Detector
    RuleDetector

The rules path is always importable. The neural path is optional and is only
imported on demand so the default install does not require Presidio/GLiNER.
"""

from __future__ import annotations

from tijori_lite.contracts import Detector
from tijori_lite.detection.rules import RuleDetector

__all__ = ["RuleDetector", "build_detector"]


def build_detector(*, neural: bool = False) -> Detector:
    """Return the configured detector implementation."""
    if neural:
        from tijori_lite.detection.neural import build_neural_detector

        return build_neural_detector()
    return RuleDetector()
