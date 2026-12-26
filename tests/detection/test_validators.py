"""Placeholder tests for structural validators (implementation pending)."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.skip(reason="validators not implemented yet")


@pytest.mark.parametrize(
    "validator_name",
    [
        "aadhaar_verhoeff",
        "pan_format",
        "gstin_checksum",
        "ifsc_format",
        "upi_handle",
        "in_mobile",
        "jwt_segments",
        "pem_private_key",
    ],
)
def test_validator_has_cases(validator_name: str) -> None:
    raise AssertionError("fill in once validators.py is implemented")
