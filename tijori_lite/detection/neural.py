"""Optional neural detector adapter (Presidio / GLiNER).

Third-party imports happen lazily inside the backend constructors so the default
rules path stays dependency-free. Missing extras or model weights raise
``DetectorError`` at build time; there is no silent fallback to the rules path.
"""

from __future__ import annotations

from typing import Protocol

from tijori_lite.contracts import Detector, DetectorError, Finding

_DEFAULT_GLINER_MODEL = "urchade/gliner_medium-v2.1"


class NeuralBackend(Protocol):
    def detect(self, text: str) -> list[Finding]: ...


class NeuralDetector(Detector):
    """Adapter over a lazily constructed Presidio or GLiNER backend."""

    def __init__(
        self,
        *,
        prefer: str = "presidio",
        model_name: str | None = None,
        backend: NeuralBackend | None = None,
    ) -> None:
        if backend is None:
            try:
                backend = _build_backend(prefer, model_name)
            except DetectorError:
                raise
            except Exception:
                raise DetectorError("neural extras not installed") from None
        self._backend = backend

    def detect(self, text: str) -> list[Finding]:
        """Return PERSON findings from the configured neural backend."""
        try:
            return self._backend.detect(text)
        except DetectorError:
            raise
        except Exception:
            raise DetectorError("neural detection failed") from None


class CompositeDetector(Detector):
    """Concatenate findings from several detectors and sort them by offset."""

    def __init__(self, *detectors: Detector) -> None:
        self._detectors = tuple(detectors)

    def detect(self, text: str) -> list[Finding]:
        """Return combined findings, sorted by start offset.

        Overlaps are intentionally preserved; the policy layer resolves them.
        Any internal failure is re-raised as ``DetectorError`` with a generic
        message that never includes the input or matched text.
        """
        try:
            findings: list[Finding] = []
            for detector in self._detectors:
                findings.extend(detector.detect(text))
            findings = [finding for finding in findings if finding.end > finding.start]
            findings.sort(
                key=lambda finding: (
                    finding.start,
                    finding.end,
                    finding.entity_type,
                    finding.source,
                )
            )
            return findings
        except DetectorError:
            raise
        except Exception:
            raise DetectorError("detection failed") from None


class _PresidioBackend:
    """Presidio analyzer backend (imported only when constructed)."""

    def __init__(self) -> None:
        from presidio_analyzer import AnalyzerEngine

        self._analyzer = AnalyzerEngine()

    def detect(self, text: str) -> list[Finding]:
        results = self._analyzer.analyze(text=text, language="en", entities=["PERSON"])
        findings: list[Finding] = []
        for result in results:
            if getattr(result, "entity_type", None) != "PERSON":
                continue
            start = int(result.start)
            end = int(result.end)
            if end <= start:
                continue
            score = float(getattr(result, "score", 1.0))
            findings.append(Finding("PERSON", start, end, score, "presidio"))
        return findings


class _GlinerBackend:
    """GLiNER backend (weights are loaded only when constructed)."""

    def __init__(self, model_name: str | None = None) -> None:
        from gliner import GLiNER

        self._model = GLiNER.from_pretrained(model_name or _DEFAULT_GLINER_MODEL)

    def detect(self, text: str) -> list[Finding]:
        entities = self._model.predict_entities(text, ["person"])
        findings: list[Finding] = []
        for entity in entities:
            label = str(entity.get("label", "")).lower()
            if label != "person":
                continue
            start = int(entity["start"])
            end = int(entity["end"])
            if end <= start:
                continue
            score = float(entity.get("score", 1.0))
            findings.append(Finding("PERSON", start, end, score, "gliner"))
        return findings


def _build_backend(prefer: str, model_name: str | None = None) -> NeuralBackend:
    if prefer == "presidio":
        return _PresidioBackend()
    if prefer == "gliner":
        return _GlinerBackend(model_name)
    raise DetectorError("unknown neural backend")


def build_neural_detector(*, prefer: str = "presidio", model_name: str | None = None) -> Detector:
    """Lazily construct the neural detector, raising if extras are unavailable."""
    return NeuralDetector(prefer=prefer, model_name=model_name)
