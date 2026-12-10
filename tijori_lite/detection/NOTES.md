# Detection — pre-existing recognizer inventory

Scope: this file inventories what already exists in the `tijori_proj` repo that the
detection layer could reuse. Nothing outside `tijori_lite/detection/` was modified.

## What exists today

- `tijori_lite/detection/__init__.py` — empty. No recognizer code in the repo.
- No vendored Presidio analyzers/recognizers, no spaCy pipelines, no GLiNER models,
  and no Indian-ID recognizer implementations (Aadhaar/PAN/GSTIN/IFSC/UPI/mobile).
- `eval/` contains only `.gitkeep` (owned by P4). There are **no** evaluation or
  leak-test scripts to reuse yet.
- `tests/detection/` contained only `.gitkeep`. No existing detection tests.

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
