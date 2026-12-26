"""Behavioural tests for secret detectors and the combined RuleDetector.

Every key/token here is obviously fake and assembled with string concatenation
so secret scanners and push-protection do not flag this repository. Tokens are
synthetic shapes only; none are live credentials.
"""

from __future__ import annotations

import base64
import json
import time

import pytest

from tijori_lite.contracts import DetectorError
from tijori_lite.detection.rules import MAX_INPUT_LEN, RuleDetector


def _aws_access_key(prefix: str = "AKIA") -> str:
    return prefix + "FAKEKEY" + "0" * 9


def _aws_secret_key() -> str:
    return "Ab0/" * 10


def _github_token() -> str:
    return "ghp_" + "0123456789abcdef" + "0123456789ABCDEF" + "ghij"


def _github_pat() -> str:
    return "github_pat_" + "A" * 82


def _openai_key() -> str:
    return "sk-" + "A1b2C3d4E5" * 3


def _openai_project_key() -> str:
    return "sk-proj-" + "A1b2C3d4E5" * 4


def _anthropic_key() -> str:
    return "sk-ant-" + "Aa1Bb2Cc3Dd4" * 2 + "Aa1Bb2"


def _b64(value: object) -> str:
    if isinstance(value, str):
        raw = value.encode()
    else:
        raw = json.dumps(value, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _jwt(header: object | None = None, payload: object | None = None, sig: str = "c2ln") -> str:
    header = {"alg": "HS256", "typ": "JWT"} if header is None else header
    payload = {"sub": "123"} if payload is None else payload
    return f"{_b64(header)}.{_b64(payload)}.{sig}"


def _pem_block(with_end: bool = True) -> str:
    lines = [
        "-----BEGIN RSA PRIVATE KEY-----",
        "MIIEfakefakefakefakefake",
        "ZmFrZWZha2VibG9ja2JvZHk=",
    ]
    if with_end:
        lines.append("-----END RSA PRIVATE KEY-----")
    return "\n".join(lines)


def _detect(text: str) -> list:
    return RuleDetector().detect(text)


def _of_type(text: str, entity_type: str) -> list:
    return [f for f in _detect(text) if f.entity_type == entity_type]


# --------------------------------------------------------------------------- AWS access key


@pytest.mark.parametrize("prefix", ["AKIA", "ASIA", "AGPA", "AIDA", "AROA", "ANPA", "ANVA"])
def test_aws_access_key_prefixes(prefix: str) -> None:
    key = _aws_access_key(prefix)
    text = f"aws access key {key} end"

    findings = _of_type(text, "AWS_ACCESS_KEY")

    assert len(findings) == 1
    match = findings[0]
    assert text[match.start : match.end] == key


@pytest.mark.parametrize(
    "bad",
    [
        "AKIA" + "FAKEKEY" + "0" * 8,
        "AKIA" + "FAKEKEY" + "0" * 10,
        "akia" + "FAKEKEY" + "0" * 9,
        "X" + _aws_access_key() + "Y",
    ],
)
def test_aws_access_key_near_misses(bad: str) -> None:
    assert _of_type(bad, "AWS_ACCESS_KEY") == []


# --------------------------------------------------------------------------- AWS secret key


def test_aws_secret_key_with_context() -> None:
    key = _aws_secret_key()
    text = f'aws_secret_access_key = "{key}"'

    findings = _of_type(text, "AWS_SECRET_KEY")

    assert len(findings) == 1
    match = findings[0]
    assert text[match.start : match.end] == key


@pytest.mark.parametrize("keyword", ["secret_access_key", "AWS_SECRET", "aws_secret_access_key"])
def test_aws_secret_key_accepts_context_variants(keyword: str) -> None:
    key = _aws_secret_key()
    assert len(_of_type(f'{keyword}: "{key}"', "AWS_SECRET_KEY")) == 1


def test_aws_secret_key_requires_context() -> None:
    key = _aws_secret_key()
    assert _of_type(f'blob = "{key}"', "AWS_SECRET_KEY") == []


def test_aws_secret_key_context_must_be_near() -> None:
    key = _aws_secret_key()
    text = "aws_secret_access_key " + ("x" * 300) + " " + key
    assert _of_type(text, "AWS_SECRET_KEY") == []


@pytest.mark.parametrize(
    "bad",
    [
        "Ab0/" * 9 + "Ab0",
        "Ab0/" * 10 + "Ab0",
        "abc",
    ],
)
def test_aws_secret_key_wrong_length(bad: str) -> None:
    assert _of_type(f"aws_secret_access_key = {bad}", "AWS_SECRET_KEY") == []


def test_aws_secret_key_inside_longer_base64_token() -> None:
    key = _aws_secret_key()
    assert _of_type(f"secret_access_key = X{key}Y", "AWS_SECRET_KEY") == []


# --------------------------------------------------------------------------- GitHub


@pytest.mark.parametrize("token_factory", [_github_token, _github_pat])
def test_github_token_positive(token_factory) -> None:
    token = token_factory()
    text = f"github token: {token}\n"

    findings = _of_type(text, "GITHUB_TOKEN")

    assert len(findings) == 1
    match = findings[0]
    assert text[match.start : match.end] == token


@pytest.mark.parametrize(
    "bad",
    [
        "ghp_" + "0" * 35,
        "ghx_" + "0" * 36,
        "github_pat_" + "A" * 81,
        "X" + _github_token() + "Y",
        "<TJ_GITHUB_TOKEN>",
    ],
)
def test_github_token_near_misses(bad: str) -> None:
    assert _of_type(bad, "GITHUB_TOKEN") == []


# --------------------------------------------------------------------------- OpenAI / Anthropic


@pytest.mark.parametrize("token_factory", [_openai_key, _openai_project_key])
def test_openai_key_positive(token_factory) -> None:
    token = token_factory()
    text = f"openai api key is {token}"

    findings = _of_type(text, "OPENAI_KEY")

    assert len(findings) == 1
    match = findings[0]
    assert text[match.start : match.end] == token


@pytest.mark.parametrize(
    "bad",
    [
        "sk-learn",
        "sk-short",
        "sk-",
        "sk-" + "a" * 19,
        "<TJ_OPENAI_KEY>",
    ],
)
def test_openai_key_near_misses(bad: str) -> None:
    assert _of_type(bad, "OPENAI_KEY") == []


def test_anthropic_key_is_not_also_openai() -> None:
    token = _anthropic_key()
    text = f"anthropic key {token}"

    assert len(_of_type(text, "ANTHROPIC_KEY")) == 1
    assert _of_type(text, "OPENAI_KEY") == []


def test_anthropic_key_positive_and_near_misses() -> None:
    token = _anthropic_key()
    text = f"key={token}"

    findings = _of_type(text, "ANTHROPIC_KEY")
    assert len(findings) == 1
    assert text[findings[0].start : findings[0].end] == token

    assert _of_type("sk-ant-short", "ANTHROPIC_KEY") == []
    assert _of_type("<TJ_ANTHROPIC_KEY>", "ANTHROPIC_KEY") == []


# --------------------------------------------------------------------------- JWT


def test_jwt_positive_spans_all_segments() -> None:
    token = _jwt()
    text = f"Authorization: Bearer {token}"

    findings = _of_type(text, "JWT")

    assert len(findings) == 1
    match = findings[0]
    assert text[match.start : match.end] == token
    assert token.startswith("eyJ")


@pytest.mark.parametrize(
    "bad",
    [
        "eyJhbGciOiJIUzI1NiJ9",
        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ",
        "not.a.jwt",
        "<TJ_JWT>",
    ],
)
def test_jwt_near_misses(bad: str) -> None:
    assert _of_type(bad, "JWT") == []


def test_jwt_header_must_decode_to_json() -> None:
    invalid_header = _jwt(header='{"alg": "HS256"')
    assert invalid_header.startswith("eyJ")
    assert _of_type(f"token {invalid_header}", "JWT") == []


def test_jwt_not_matched_inside_longer_base64_token() -> None:
    token = _jwt()
    assert _of_type(f"X{token}Y", "JWT") == []


def test_jwt_four_segments_rejected() -> None:
    token = _jwt() + ".extra"
    assert _of_type(token, "JWT") == []


# --------------------------------------------------------------------------- PEM private key


def test_pem_block_span_includes_end_line() -> None:
    block = _pem_block()
    text = f"notes\n{block}\nfooter"

    findings = _of_type(text, "PEM_PRIVATE_KEY")

    assert len(findings) == 1
    match = findings[0]
    matched = text[match.start : match.end]
    assert matched.startswith("-----BEGIN RSA PRIVATE KEY-----")
    assert matched.endswith("-----END RSA PRIVATE KEY-----")


def test_pem_missing_end_spans_to_end_of_text() -> None:
    block = _pem_block(with_end=False)
    text = f"notes\n{block}\ntrailing body without end"

    findings = _of_type(text, "PEM_PRIVATE_KEY")

    assert len(findings) == 1
    match = findings[0]
    assert match.start == text.index("-----BEGIN RSA PRIVATE KEY-----")
    assert match.end == len(text)


def test_pem_placeholder_not_detected() -> None:
    assert _of_type("<TJ_PEM_PRIVATE_KEY>", "PEM_PRIVATE_KEY") == []


# --------------------------------------------------------------------------- placeholders


def test_masked_placeholders_are_never_redetected() -> None:
    text = (
        "aws <TJ_AWS_ACCESS_KEY> <TJ_AWS_SECRET_KEY> "
        "<TJ_GITHUB_TOKEN> <TJ_OPENAI_KEY> <TJ_ANTHROPIC_KEY> "
        "<TJ_JWT> <TJ_PEM_PRIVATE_KEY>"
    )

    assert _of_type(text, "AWS_ACCESS_KEY") == []
    assert _of_type(text, "AWS_SECRET_KEY") == []
    assert _of_type(text, "GITHUB_TOKEN") == []
    assert _of_type(text, "OPENAI_KEY") == []
    assert _of_type(text, "ANTHROPIC_KEY") == []
    assert _of_type(text, "JWT") == []
    assert _of_type(text, "PEM_PRIVATE_KEY") == []


# --------------------------------------------------------------------------- combined detector


def test_detect_combines_all_entities_sorted_with_nonzero_spans() -> None:
    pan = "ABCPE1234F"
    email = "name@example.com"
    aws_key = _aws_access_key()
    text = f"{pan} then {email} then {aws_key}"

    findings = _detect(text)
    entity_types = {f.entity_type for f in findings}

    assert {"PAN", "EMAIL", "AWS_ACCESS_KEY"} <= entity_types
    assert [f.start for f in findings] == sorted(f.start for f in findings)
    assert all(f.end > f.start for f in findings)
    assert all(text[f.start : f.end] for f in findings)


def test_oversized_input_is_rejected_without_leaking_text() -> None:
    filler = "SECRETVALUE" * 1000
    text = filler + ("x" * (MAX_INPUT_LEN + 1 - len(filler)))

    with pytest.raises(DetectorError) as excinfo:
        RuleDetector().detect(text)

    assert "SECRETVALUE" not in str(excinfo.value)


def test_one_megabyte_pathological_input_finishes_quickly() -> None:
    pathological = ("eyJ" * 333_334)[:1_000_000]

    started = time.perf_counter()
    findings = RuleDetector().detect(pathological)
    elapsed = time.perf_counter() - started

    assert elapsed < 2.0
    assert all(f.end > f.start for f in findings)
