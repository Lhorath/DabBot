from __future__ import annotations

import os
from pathlib import Path


def test_env_example_lists_required_keys():
    example = Path(__file__).resolve().parents[1] / ".env.example"
    text = example.read_text(encoding="utf-8")
    for key in (
        "DISCORD_TOKEN",
        "GEMINI_API_KEY",
        "MAIN_CHANNEL_ID",
        "APPROVED_CHANNELS",
        "BOT_NAMES",
        "TRIGGER_WORDS",
        "DAB_GIF_URL",
    ):
        assert key in text


def test_gitignore_excludes_secrets_and_runtime():
    gi = Path(__file__).resolve().parents[1] / ".gitignore"
    text = gi.read_text(encoding="utf-8")
    assert ".env" in text
    assert "!.env.example" in text
    assert "log.txt" in text
    assert "journal.txt" in text
    assert "macros.json" in text
    assert ".venv/" in text


def test_model_name_unchanged(bot_module):
    assert bot_module.MODEL_NAME == "gemini-2.5-flash"


def test_discord_token_loaded_from_env(bot_module):
    # Module already imported; just assert the attribute exists and is str|None
    assert bot_module.DISCORD_TOKEN is None or isinstance(bot_module.DISCORD_TOKEN, str)
