"""Import/wiring smoke tests for the detection scaffold."""

from __future__ import annotations

import pytest

from tijori_lite.contracts import Detector
from tijori_lite.detection import RuleDetector, build_detector


def test_public_exports_are_available() -> None:
    assert isinstance(RuleDetector, type)
    assert callable(build_detector)


def test_rule_detector_satisfies_detector_protocol() -> None:
    assert isinstance(RuleDetector(), Detector)


def test_build_detector_defaults_to_rules() -> None:
    assert isinstance(build_detector(), RuleDetector)


def test_rule_detector_detect_is_not_implemented_yet() -> None:
    with pytest.raises(NotImplementedError):
        RuleDetector().detect("sample text")
