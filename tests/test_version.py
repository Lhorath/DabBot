from __future__ import annotations

from pathlib import Path


def test_version_file_is_integer():
    version_path = Path(__file__).resolve().parents[1] / "VERSION"
    text = version_path.read_text(encoding="utf-8").strip()
    assert text.isdigit()
    assert int(text) >= 41


def test_bot_loads_revision_from_version(bot_module):
    version_path = Path(__file__).resolve().parents[1] / "VERSION"
    expected = version_path.read_text(encoding="utf-8").strip()
    assert bot_module.REVISION == expected
    assert bot_module.REVISION_LABEL == f"Revision {expected}"
