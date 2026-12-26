"""Placeholder tests for pattern definitions (implementation pending)."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.skip(reason="patterns not implemented yet")


@pytest.mark.parametrize(
    "entity_type",
    [
        "AADHAAR",
        "PAN",
        "GSTIN",
        "IFSC",
        "UPI_ID",
        "IN_MOBILE",
        "EMAIL",
        "AWS_ACCESS_KEY",
        "AWS_SECRET_KEY",
        "GITHUB_TOKEN",
        "OPENAI_KEY",
        "ANTHROPIC_KEY",
        "JWT",
        "PEM_PRIVATE_KEY",
    ],
)
def test_pattern_defined_for_entity(entity_type: str) -> None:
    raise AssertionError("fill in once patterns.py is implemented")
