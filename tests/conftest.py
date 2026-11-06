"""
Shared fixtures. Importing bot.py constructs a Gemini client; we patch that
so tests never need a real API key or network.
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def bot_module():
    """Import bot once with Gemini client construction mocked."""
    with patch("google.genai.Client", return_value=MagicMock()):
        import bot as bot_mod  # noqa: WPS433
    return bot_mod


@pytest.fixture
def tmp_persona(tmp_path, bot_module, monkeypatch):
    path = tmp_path / "persona.txt"
    path.write_text("PERSONA_MARKER_CONTENT\nLine two.", encoding="utf-8")
    monkeypatch.setattr(bot_module, "PERSONA_FILE", str(path))
    return path


@pytest.fixture
def tmp_macros(tmp_path, bot_module, monkeypatch):
    path = tmp_path / "macros.json"
    monkeypatch.setattr(bot_module, "MACROS_FILE", str(path))
    return path
