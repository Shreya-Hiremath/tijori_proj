"""Regex building blocks for rule-based detection.

Patterns are intentionally permissive enough to find candidates inside prose,
JSON and code blocks; structural validators in ``validators.py`` decide whether
a candidate is a real finding. Matched text is never stored by this module.
"""

from __future__ import annotations

import re

from tijori_lite.detection.validators import DEFAULT_UPI_PROVIDERS

AADHAAR = re.compile(
    r"(?<!\d)(?<!\d[ -])[2-9][0-9]{3}[ -]?[0-9]{4}[ -]?[0-9]{4}(?![ -]?[0-9])"
)

PAN = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]{5}[0-9]{4}[A-Za-z](?![A-Za-z0-9])")

GSTIN = re.compile(
    r"(?<![A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z](?![A-Z0-9])"
)

IFSC = re.compile(r"(?<![A-Z0-9])[A-Z]{4}0[A-Z0-9]{6}(?![A-Z0-9])")


def _build_upi_pattern(providers: frozenset[str] | set[str]) -> re.Pattern[str]:
    alternation = "|".join(re.escape(p) for p in sorted(providers, key=len, reverse=True))
    return re.compile(
        rf"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._-]{{2,64}}@(?:{alternation})"
        rf"(?![A-Za-z0-9_-])(?!\.[A-Za-z])",
        re.IGNORECASE,
    )


UPI_ID = _build_upi_pattern(DEFAULT_UPI_PROVIDERS)

IN_MOBILE = re.compile(
    r"(?<!\d)(?:"
    r"\+(?:91[ -]?)?[6-9][0-9]{4}[ -]?[0-9]{5}"
    r"|91[ -][6-9][0-9]{4}[ -]?[0-9]{5}"
    r"|0[ -]?[6-9][0-9]{4}[ -]?[0-9]{5}"
    r"|[6-9][0-9]{4}[ -]?[0-9]{5}"
    r")(?!\d)"
)

EMAIL = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+"
    r"(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?![A-Za-z0-9-])"
)

PATTERNS: dict[str, re.Pattern[str]] = {
    "AADHAAR": AADHAAR,
    "PAN": PAN,
    "GSTIN": GSTIN,
    "IFSC": IFSC,
    "UPI_ID": UPI_ID,
    "IN_MOBILE": IN_MOBILE,
    "EMAIL": EMAIL,
}
