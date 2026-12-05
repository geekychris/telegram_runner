"""Reproduces TELER-1: empty allowlist admits everyone; /run shell-injects args."""

import asyncio
from types import SimpleNamespace

from telegram_harness.bot import _is_authorized
from telegram_harness.commands.run import RunCommand
from telegram_harness.config import AppConfig


def _update(user_id: int = 12345, chat_id: int = 67890):
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_chat=SimpleNamespace(id=chat_id),
    )


def test_empty_allowlist_refuses_everyone():
    config = AppConfig()
    assert config.telegram.allowed_chat_ids == []
    assert config.telegram.allowed_user_ids == []
    assert _is_authorized(_update(), config) is False


def test_run_args_do_not_execute_second_command(tmp_path):
    marker = tmp_path / "pwned"
    config = AppConfig()
    config.run_commands.enabled = True
    config.run_commands.allowed_commands = {"echo": "echo"}

    asyncio.run(RunCommand().execute(f"echo hi; touch {marker}", config))

    assert not marker.exists(), "second command after ';' was executed by the shell"


def test_allow_all_is_explicit_opt_in():
    config = AppConfig()
    config.telegram.allow_all = True
    assert _is_authorized(_update(), config) is True


def test_populated_allowlist_still_enforced():
    config = AppConfig()
    config.telegram.allowed_user_ids = [1]
    assert _is_authorized(_update(user_id=1), config) is True
    assert _is_authorized(_update(user_id=2), config) is False


def test_run_args_still_passed_as_arguments(tmp_path):
    config = AppConfig()
    config.run_commands.allowed_commands = {"echo": "echo"}
    result = asyncio.run(RunCommand().execute("echo 'a b' $HOME", config))
    assert result.detail.strip() == "a b $HOME"


def test_unbalanced_quote_fails_cleanly():
    config = AppConfig()
    config.run_commands.allowed_commands = {"echo": "echo"}
    result = asyncio.run(RunCommand().execute("echo 'oops", config))
    assert result.status.name == "FAILED"


def test_args_placeholder_template(tmp_path):
    marker = tmp_path / "pwned"
    config = AppConfig()
    config.run_commands.allowed_commands = {"say": "echo start {args}"}
    result = asyncio.run(RunCommand().execute(f"say 'a b'; touch {marker}", config))
    assert not marker.exists()
    assert result.detail.strip().startswith("start a b")
