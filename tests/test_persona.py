from __future__ import annotations

from pathlib import Path


def test_get_system_instruction_includes_persona(bot_module, tmp_persona, monkeypatch):
    monkeypatch.setattr(bot_module, "TRIGGER_WORDS", ["clanker", "toaster"])
    text = bot_module.get_system_instruction()
    assert "PERSONA_MARKER_CONTENT" in text
    assert "clanker" in text
    assert "BREVITY" in text


def test_get_system_instruction_missing_file_fallback(bot_module, tmp_path, monkeypatch):
    missing = tmp_path / "does-not-exist.txt"
    monkeypatch.setattr(bot_module, "PERSONA_FILE", str(missing))
    monkeypatch.setattr(bot_module, "TRIGGER_WORDS", ["clanker"])
    text = bot_module.get_system_instruction()
    assert "cybernetic goblin named Russ T." in text
    assert "BREVITY" in text


def test_active_persona_file_exists_and_nonempty():
    persona = Path(__file__).resolve().parents[1] / "persona.txt"
    assert persona.is_file()
    content = persona.read_text(encoding="utf-8")
    assert "Russ T." in content
    assert len(content) > 1000
