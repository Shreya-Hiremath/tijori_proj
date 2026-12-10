"""Placeholder tests for RuleDetector behaviour (implementation pending)."""

from __future__ import annotations

import pytest

from tijori_lite.detection import RuleDetector

pytestmark = pytest.mark.skip(reason="RuleDetector logic not implemented yet")


def test_detects_entity_and_returns_offsets_only() -> None:
    detector = RuleDetector()
    findings = detector.detect("PAN ABCDE1234F")
    assert findings
    finding = findings[0]
    assert finding.entity_type == "PAN"
    assert "ABCDE1234F" not in str(finding)

    assert detector
