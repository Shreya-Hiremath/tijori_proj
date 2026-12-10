"""Tijori Lite detection package.

Public API:
    build_detector(neural: bool = False) -> Detector
    RuleDetector
    CompositeDetector
    NeuralDetector

The rules path is always importable. The neural adapters import Presidio/GLiNER
lazily when a neural detector is built, so the default install needs neither.
"""

from __future__ import annotations

from tijori_lite.contracts import Detector
from tijori_lite.detection.neural import (
    CompositeDetector,
    NeuralDetector,
    build_neural_detector,
)
from tijori_lite.detection.rules import RuleDetector

__all__ = [
    "CompositeDetector",
    "NeuralDetector",
    "RuleDetector",
    "build_detector",
]


def build_detector(neural: bool = False) -> Detector:
    """Return the configured detector implementation.

    With ``neural=False`` (default) this returns :class:`RuleDetector` only and
    performs no heavy imports. With ``neural=True`` it returns a
    :class:`CompositeDetector` of rules plus the optional neural adapter, raising
    ``DetectorError`` if the neural extras or model weights are unavailable.
    """
    rule_detector = RuleDetector()
    if not neural:
        return rule_detector
    return CompositeDetector(rule_detector, build_neural_detector())
