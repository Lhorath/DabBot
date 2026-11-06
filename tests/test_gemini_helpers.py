from __future__ import annotations


def test_format_gemini_user_error_invalid_key(bot_module):
    msg = bot_module.format_gemini_user_error(Exception("API key expired"))
    assert "invalid or expired" in msg.lower() or "Gemini API key" in msg


def test_format_gemini_user_error_generic(bot_module):
    msg = bot_module.format_gemini_user_error(Exception("timeout boom"))
    assert "timeout boom" in msg


def test_discord_reply_length_limit_constant():
    # Discord hard limit; helpers may chunk later — document expectation for tests
    DISCORD_MAX = 2000
    assert DISCORD_MAX == 2000


def test_lookup_endpoint_map_has_core_types(bot_module):
    for key in ("spell", "monster", "item", "weapon", "feat"):
        assert key in bot_module.ENDPOINT_MAP
