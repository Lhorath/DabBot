from __future__ import annotations

import json


def test_load_macros_missing_file(bot_module, tmp_macros):
    assert not tmp_macros.exists()
    assert bot_module.load_macros() == {}


def test_save_and_load_macros(bot_module, tmp_macros):
    data = {"123": {"sword": "1d8+2"}}
    bot_module.save_macros(data)
    assert tmp_macros.is_file()
    loaded = bot_module.load_macros()
    assert loaded == data


def test_load_macros_corrupt_json(bot_module, tmp_macros):
    tmp_macros.write_text("{not-json", encoding="utf-8")
    assert bot_module.load_macros() == {}
