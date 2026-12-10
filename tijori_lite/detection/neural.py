"""Optional neural detector adapter (Presidio / GLiNER).

Scaffold only. The optional third-party dependencies are declared under the
``neural`` extra and must be imported lazily inside functions so the default
rules path has no hard dependency on them.
"""

from __future__ import annotations

from tijori_lite.contracts import Detector, Finding


class NeuralDetector(Detector):
    """Adapter over optional Presidio / GLiNER recognizers.

    Scaffold only: ``detect`` is not implemented yet.
    """

    def __init__(self, *, prefer: str = "presidio") -> None:
        self._prefer = prefer

    def detect(self, text: str) -> list[Finding]:
        """Return findings from the configured neural backend."""
        raise NotImplementedError("NeuralDetector.detect is not implemented yet")


def build_neural_detector(*, prefer: str = "presidio") -> Detector:
    """Lazily construct the neural detector, importing deps on first use."""
    raise NotImplementedError("neural adapter is not implemented yet")
