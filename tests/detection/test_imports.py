"""Import/wiring smoke tests for the detection scaffold."""

from __future__ import annotations

from tijori_lite.contracts import Detector
from tijori_lite.detection import RuleDetector, build_detector


def test_public_exports_are_available() -> None:
    assert isinstance(RuleDetector, type)
    assert callable(build_detector)


def test_rule_detector_satisfies_detector_protocol() -> None:
    assert isinstance(RuleDetector(), Detector)


def test_build_detector_defaults_to_rules() -> None:
    assert isinstance(build_detector(), RuleDetector)


def test_build_detector_returns_detector_protocol_instances() -> None:
    assert isinstance(build_detector(), Detector)
    assert isinstance(build_detector(False), Detector)
    assert isinstance(build_detector(neural=False), Detector)


def test_rule_detector_returns_no_findings_for_benign_text() -> None:
    assert RuleDetector().detect("sample text") == []
