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
