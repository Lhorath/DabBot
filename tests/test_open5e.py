from __future__ import annotations

from unittest.mock import MagicMock, patch


def test_query_open5e_smart_targeted_exact(bot_module):
    fake = {"type": "items", "data": {"name": "Torch"}}
    with patch.object(bot_module, "fetch_from_api", side_effect=[fake]) as mocked:
        result = bot_module.query_open5e_smart("items torch")
    assert result == fake
    mocked.assert_called()


def test_query_open5e_smart_none(bot_module):
    with patch.object(bot_module, "fetch_from_api", return_value=None):
        assert bot_module.query_open5e_smart("zzzz-not-a-thing") is None


def test_fetch_from_api_handles_request_error(bot_module):
    with patch("bot.requests.get", side_effect=bot_module.requests.RequestException("down")):
        assert bot_module.fetch_from_api("spells", "fireball") is None


def test_build_dynamic_embed_spell(bot_module):
    result = {
        "type": "spells",
        "data": {
            "name": "Fireball",
            "desc": "A bright streak…",
            "level": "3",
            "range": "150 feet",
            "components": "V, S, M",
        },
    }
    embed = bot_module.build_dynamic_embed(result)
    assert embed.title == "Fireball"
    assert embed.color.value == bot_module.EMBED_COLOR
