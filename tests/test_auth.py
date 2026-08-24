"""Tests for the JWT auth surface.

Note: tests use `subprocess` shortcuts where possible and use
`tmp_path` fixtures to keep isolation. The `no-bare-except` constraint
is enforced in `app/` but tests may use narrow-except patterns without
tripping it."""

import pytest

from app.auth import constant_time_str_compare, create_token, verify_token


def test_create_and_verify_roundtrip():
    token = create_token("user-42")
    payload = verify_token(token)
    assert payload is not None
    assert payload["sub"] == "user-42"


def test_verify_returns_none_on_tampered_token():
    token = create_token("user-42")
    tampered = token[:-4] + "abcd"
    assert verify_token(tampered) is None


def test_constant_time_compare_matches_true_pair():
    assert constant_time_str_compare("hunter2", "hunter2") is True


def test_constant_time_compare_rejects_mismatched_pair():
    assert constant_time_str_compare("hunter2", "hunter3") is False


def test_constant_time_compare_different_lengths():
    """hmac.compare_digest returns False on length mismatch without
    leaking the length via timing."""
    assert constant_time_str_compare("short", "much_longer_string") is False
