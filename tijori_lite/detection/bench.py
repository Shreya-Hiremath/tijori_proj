"""Micro benchmark for the rule and optional neural detection paths.

Prints only timings and machine information. Synthetic snippet text is never
printed, logged or included in exceptions.
"""

from __future__ import annotations

import argparse
import os
import platform
import statistics
import time

from tijori_lite.contracts import Detector, DetectorError
from tijori_lite.detection import build_detector


def _synthetic_snippets(count: int) -> list[str]:
    pan = "ABCPE1234F"
    email = "benchmark@example.com"
    mobile = "9876543210"
    aws_access_key = "AKIA" + "FAKEKEY" + "0" * 9
    aws_secret = "Ab0/" * 10
    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJiZW5jaG1hcmsifQ.c2ln"
    base = (
        f"Contact {email} or {mobile}. PAN {pan}. "
        f"key {aws_access_key} aws_secret_access_key={aws_secret} token {jwt}"
    )
    return [f"{base} request-{index}" for index in range(count)]


def _percentile(samples: list[float], percentile: float) -> float:
    if not samples:
        return 0.0
    ordered = sorted(samples)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * percentile / 100.0
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _machine_info() -> list[str]:
    uname = platform.uname()
    cpu = platform.processor().strip() or uname.machine or "unknown"
    cores = os.cpu_count() or "unknown"
    return [
        f"CPU: {cpu} ({cores} logical cores)",
        f"Python: {platform.python_version()}",
        f"Platform: {uname.system} {uname.release} ({uname.machine})",
    ]


def _benchmark(name: str, detector: Detector, snippets: list[str]) -> None:
    for snippet in snippets[: min(5, len(snippets))]:
        detector.detect(snippet)

    samples: list[float] = []
    for snippet in snippets:
        started = time.perf_counter()
        detector.detect(snippet)
        samples.append((time.perf_counter() - started) * 1000.0)

    median = statistics.median(samples)
    p95 = _percentile(samples, 95)
    print(f"{name}: median={median:.3f} ms  p95={p95:.3f} ms  n={len(samples)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark Tijori detection latency")
    parser.add_argument("--iterations", type=int, default=200)
    parser.add_argument("--path", choices=("rules", "neural", "both"), default="both")
    args = parser.parse_args(argv)

    if args.iterations <= 0:
        parser.error("--iterations must be positive")

    print("Tijori detection benchmark")
    for line in _machine_info():
        print(line)

    snippets = _synthetic_snippets(args.iterations)

    if args.path in ("rules", "both"):
        _benchmark("rules", build_detector(), snippets)

    if args.path in ("neural", "both"):
        try:
            neural_detector = build_detector(neural=True)
        except DetectorError:
            print("neural: unavailable (neural extras not installed)")
        else:
            _benchmark("neural", neural_detector, snippets)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
