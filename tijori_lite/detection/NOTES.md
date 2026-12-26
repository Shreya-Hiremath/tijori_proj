# Detection — pre-existing recognizer inventory

Scope: this file inventories what already exists in the `tijori_proj` repo that the
detection layer could reuse. Nothing outside `tijori_lite/detection/` was modified.

## What exists today

- No pre-existing recognizer logic from other owners: no vendored Presidio
  recognizers, no spaCy pipelines, no GLiNER models, and no Indian-ID recognizers
  from outside P2's `tijori_lite/detection/` package.
- Presidio, GLiNER, spaCy and transformers are **not installed** in this environment
  (only pytest/ruff from the dev extra are present).
- `eval/` contains only `.gitkeep` (owned by P4). There are **no** evaluation or
  leak-test scripts to reuse yet.
- `tijori_lite/detection/` now holds the P2 detectors (`patterns.py`,
  `validators.py`, `rules.py`, `neural.py`, `bench.py`), and `tests/detection/`
  holds their tests plus a deterministic synthetic corpus generator
  (`make_fixtures.py`, `fixtures/synthetic_samples.jsonl`). Three old scaffold
  test files remain skipped; their coverage lives in `test_indian_ids.py` and
  `test_secrets.py`.
- `tijori_lite/contracts.py` is present and carries the frozen v1 contract
  (`ENTITY_TYPES`, `Finding`, `Detector`, `DetectorError`). `ROLE.md` is not present
  in this checkout (gitignored), so the file could not be diffed against Section 2
  literally; `pyproject.toml` states it is committed byte-identical to Section 2.

## Declared but unused dependencies

`pyproject.toml` (owned by P1) declares an optional `neural` extra:

```toml
[project.optional-dependencies]
neural = ["presidio-analyzer", "presidio-anonymizer", "gliner"]
```

- The default/CI install is `pip install -e ".[dev]"`, so Presidio/GLiNER are **not**
  installed by default. The rules path must work with stdlib only.
- `.env.example` exposes `TIJORI_NEURAL=0`, so the neural path is opt-in.
- `contracts.py` allows `Finding.source` values `"rules" | "presidio" | "gliner"`,
  i.e. the contract already anticipates an adapter.

## Can they be reused through an adapter?

Yes, but only as **external** libraries, not as code already in this repo:

- `neural.py` can lazily import `presidio_analyzer.AnalyzerEngine` and map
  `RecognizerResult` (`start`, `end`, `score`, `entity_type`) to `Finding`, setting
  `source="presidio"`. Imports must happen inside functions so the default install
  does not fail.
- The same adapter can lazily import `gliner.GLiNER` and map span predictions to
  `Finding` with `source="gliner"`.
- Presidio ships **no** Indian-ID recognizers for AADHAAR/PAN/GSTIN/IFSC/UPI/
  IN_MOBILE. Those must be implemented as local regex+validator rules (and could be
  registered into Presidio later via `PatternRecognizer`, but that is out of scope).
- `PERSON` is the only entity intended to come solely from the neural path.

## Constraints carried into the scaffold

- Optional third-party imports are lazy only (no top-level `import presidio/gliner`).
- Findings never carry the matched text (frozen contract); keep offsets only.
- Any detector failure must raise `DetectorError` without including matched text.
- Do not edit `contracts.py`, `pyproject.toml`, `eval/`, or other owners' files.

## Rule design (P2 — as implemented)

Detection runs on the original request text and emits `Finding` objects with offsets
only. `RuleDetector.detect` tries each entity pattern, checks the candidate with its
validator, then applies the context gate where one is defined. Findings are returned
sorted by offset; overlaps are kept for the policy layer. Context keywords are
matched case-insensitively in a window of 80 characters on each side of the
candidate. Matched text is never stored, logged or put in an exception. Oversized
input (> 1,048,576 chars) raises `DetectorError`.

| Entity | Regex (`patterns.py`) | Validator (`validators.py`) | Context keywords |
|---|---|---|---|
| AADHAAR | `(?<!\d)(?<!\d[ -])[2-9][0-9]{3}[ -]?[0-9]{4}[ -]?[0-9]{4}(?![ -]?[0-9])` | `aadhaar_valid`: strip space/hyphen; 12 digits; first digit 2–9; Verhoeff checksum | none (shape + checksum is enough) |
| PAN | `(?<![A-Za-z0-9])[A-Za-z]{5}[0-9]{4}[A-Za-z](?![A-Za-z0-9])` | `pan_valid`: 10 chars (case-insensitive); 4th char in `ABCFGHLJPTK` | none |
| GSTIN | `(?<![A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z](?![A-Z0-9])` | `gstin_valid`: state code 01–38/97/99; embedded PAN valid; 13th char in `1-9A-Z`; 14th `Z`; mod-36 checksum | none |
| IFSC | `(?<![A-Z0-9])[A-Z]{4}0[A-Z0-9]{6}(?![A-Z0-9])` | `ifsc_valid`: exact 11-char shape, 5th char `0` | none |
| UPI_ID | `(?<![A-Za-z0-9._%+-])[A-Za-z0-9._-]{2,64}@(?:<PSP allowlist>)(?![A-Za-z0-9_-])(?!\.[A-Za-z])`, IGNORECASE; allowlist = `DEFAULT_UPI_PROVIDERS` | `upi_valid`: one `@`; local charset 2–64; no leading/trailing/double dot; provider in allowlist | none |
| IN_MOBILE | `(?<!\d)(?:\+(?:91[ -]?)?[6-9][0-9]{4}[ -]?[0-9]{5}\|91[ -][6-9][0-9]{4}[ -]?[0-9]{5}\|0[ -]?[6-9][0-9]{4}[ -]?[0-9]{5}\|[6-9][0-9]{4}[ -]?[0-9]{5})(?!\d)` | `in_mobile_valid`: strip `+`, `91`, leading `0`, spaces/hyphens; 10 digits; first digit 6–9 | none |
| EMAIL | `(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?![A-Za-z0-9-])` | `email_valid`: local ≤ 64, no leading/trailing/double dot | none |
| AWS_ACCESS_KEY | `(?<![A-Za-z0-9])(?:AKIA\|ASIA\|AGPA\|AIDA\|AROA\|ANPA\|ANVA)[A-Z0-9]{16}(?![A-Za-z0-9])` | none (pattern fixes prefix + 20 chars) | none |
| AWS_SECRET_KEY | `(?<![A-Za-z0-9/+=])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])` | none (pattern fixes 40-char charset) | **required**: `aws_secret_access_key`, `secret_access_key`, `aws_secret` |
| GITHUB_TOKEN | `gh[pousr]_[A-Za-z0-9]{36}` or `github_pat_[A-Za-z0-9_]{82}`, bounded by non-`[A-Za-z0-9_]` | none (pattern fixes prefix + length) | none |
| OPENAI_KEY | `(?<![A-Za-z0-9_-])sk-(?!ant-)(?:proj-)?[A-Za-z0-9_-]{20,200}(?![A-Za-z0-9_-])` | none (pattern fixes prefix + min length) | none |
| ANTHROPIC_KEY | `(?<![A-Za-z0-9_-])sk-ant-[A-Za-z0-9_-]{20,200}(?![A-Za-z0-9_-])` | none (pattern fixes prefix + min length) | none |
| JWT | `eyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+` with token-boundary lookarounds | `jwt_valid`: 3 non-empty segments; `eyJ` header; header base64url-decodes to a JSON object | none |
| PEM_PRIVATE_KEY | `-----BEGIN (?P<label>[A-Z0-9 ]*)PRIVATE KEY-----(?:.*?-----END (?P=label)PRIVATE KEY-----\|.*)`, DOTALL | none (BEGIN/END label match; open-ended if END missing) | none |
| PERSON | none | none | neural adapter only (`neural.py`: Presidio or GLiNER), `source` = `presidio` / `gliner` |
