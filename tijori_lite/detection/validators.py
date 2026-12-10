"""Structural validators that confirm a regex match (checksums / shape checks).

Scaffold only. Validators are pure functions that take a normalized string and
return whether it is structurally valid; they must never raise on bad input and
must never log or include the candidate value in an error.
"""

from __future__ import annotations

# TODO(P2): implement validators for AADHAAR (Verhoeff), PAN format, GSTIN
# checksum, IFSC shape, UPI handle, IN_MOBILE prefix, AWS/GitHub/OpenAI/Anthropic
# key shapes, JWT segments, and PEM header/footer consistency.
