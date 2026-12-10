"""Regex building blocks for rule-based detection.

Scaffold only. No patterns are defined yet; the per-entity regexes and context
keywords are documented in the P2 plan and will be added in a follow-up change.
"""

from __future__ import annotations

# TODO(P2): expose patterns keyed by entity type, covering every entry in
# tijori_lite.contracts.ENTITY_TYPES except the neural-only "PERSON" path.
