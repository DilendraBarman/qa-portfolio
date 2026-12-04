"""Unit tests for the bot's pure logic — these run without a browser."""
import pytest

from bot import ACTIONS, resolve


def test_env_var_is_substituted(monkeypatch):
    monkeypatch.setenv("BOT_USER", "alice")
    assert resolve("user=${BOT_USER}") == "user=alice"


def test_default_used_when_env_missing(monkeypatch):
    monkeypatch.delenv("BOT_MISSING", raising=False)
    assert resolve("${BOT_MISSING:-fallback}") == "fallback"


def test_missing_env_without_default_fails_loudly(monkeypatch):
    monkeypatch.delenv("BOT_MISSING", raising=False)
    with pytest.raises(KeyError):
        resolve("${BOT_MISSING}")


def test_non_strings_pass_through():
    assert resolve(42) == 42


def test_core_actions_registered():
    assert {"goto", "fill", "click", "expect_text", "screenshot"} <= set(ACTIONS)
