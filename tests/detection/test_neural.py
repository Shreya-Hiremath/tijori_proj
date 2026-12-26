"""Tests for the optional neural adapter and composite detector wiring."""

from __future__ import annotations

import builtins

import pytest

from tijori_lite.contracts import Detector, DetectorError, Finding
from tijori_lite.detection import RuleDetector, build_detector
from tijori_lite.detection.neural import (
    CompositeDetector,
    NeuralDetector,
    build_neural_detector,
)


class _StaticDetector:
    def __init__(self, findings: list[Finding]) -> None:
        self._findings = findings

    def detect(self, text: str) -> list[Finding]:
        return list(self._findings)


class _BoomDetector:
    def detect(self, text: str) -> list[Finding]:
        raise RuntimeError(f"detector exploded on {text}")


class _FakeBackend:
    def __init__(self, findings: list[Finding]) -> None:
        self._findings = findings

    def detect(self, text: str) -> list[Finding]:
        return list(self._findings)


class _BoomBackend:
    def detect(self, text: str) -> list[Finding]:
        raise RuntimeError(f"backend exploded on {text}")


def test_composite_concatenates_and_sorts_overlapping_findings() -> None:
    later = Finding("PERSON", 5, 10, source="presidio")
    earlier = Finding("PERSON", 0, 3, source="gliner")
    detector = CompositeDetector(_StaticDetector([later]), _StaticDetector([earlier]))

    assert isinstance(detector, Detector)
    assert detector.detect("ignored") == [earlier, later]


def test_composite_filters_zero_length_findings() -> None:
    empty = Finding("PERSON", 4, 4)
    real = Finding("PERSON", 1, 2)
    detector = CompositeDetector(_StaticDetector([empty, real]))

    assert detector.detect("ignored") == [real]


def test_composite_wraps_detector_bug_without_leaking_input() -> None:
    secret_input = "TOTALLY_SECRET_INPUT_TEXT"
    detector = CompositeDetector(_BoomDetector())

    with pytest.raises(DetectorError) as excinfo:
        detector.detect(secret_input)

    assert secret_input not in str(excinfo.value)


def test_neural_detector_returns_backend_findings() -> None:
    finding = Finding("PERSON", 0, 4, source="presidio")
    detector = NeuralDetector(backend=_FakeBackend([finding]))

    assert isinstance(detector, Detector)
    assert detector.detect("Jane") == [finding]


def test_neural_detector_wraps_backend_bug_without_leaking_input() -> None:
    secret_input = "ANOTHER_SECRET_INPUT_TEXT"
    detector = NeuralDetector(backend=_BoomBackend())

    with pytest.raises(DetectorError) as excinfo:
        detector.detect(secret_input)

    assert secret_input not in str(excinfo.value)


def test_neural_without_extras_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name.startswith(("presidio", "gliner")):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)

    with pytest.raises(DetectorError, match="neural extras not installed"):
        build_detector(neural=True)


def test_neural_gliner_without_extras_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    real_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name.startswith(("presidio", "gliner")):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)

    with pytest.raises(DetectorError, match="neural extras not installed"):
        build_neural_detector(prefer="gliner")


def test_neural_build_uses_mocked_presidio_backend(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("presidio_analyzer")
    import tijori_lite.detection.neural as neural

    class FakePresidioBackend:
        def detect(self, text: str) -> list[Finding]:
            return [Finding("PERSON", 0, len(text), source="presidio")]

    monkeypatch.setattr(neural, "_PresidioBackend", FakePresidioBackend)

    detector = build_detector(neural=True)

    assert isinstance(detector, Detector)
    assert not isinstance(detector, RuleDetector)
    findings = detector.detect("Jane Doe")
    assert any(f.entity_type == "PERSON" and f.source == "presidio" for f in findings)


def test_neural_build_uses_mocked_gliner_backend(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("gliner")
    import tijori_lite.detection.neural as neural

    class FakeGlinerBackend:
        def detect(self, text: str) -> list[Finding]:
            return [Finding("PERSON", 0, len(text), source="gliner")]

    monkeypatch.setattr(neural, "_GlinerBackend", FakeGlinerBackend)

    detector = build_neural_detector(prefer="gliner")

    assert isinstance(detector, Detector)
    findings = detector.detect("Jane Doe")
    assert any(f.entity_type == "PERSON" and f.source == "gliner" for f in findings)
