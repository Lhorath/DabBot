# Commands

Authoritative detailed reference also lives at repository root [`commands.md`](../commands.md). Current revision is in [`VERSION`](../VERSION). This doc summarizes inventory for developers.

**Matching:** command checks use a lowercased message string (`!Help` ≡ `!help`).  
**Framework:** all handlers are in `bot.py` → `on_message` (no aliases table beyond case; no slash commands).  
**Permissions:** no Discord permission checks — any member who can send messages can invoke utilities.

| Command | Arguments | Optional | Gemini | Source |
|---------|-----------|----------|--------|--------|
| `!help` | none | — | No | `bot.py` |
| `!roll` | dice string and/or macro name | multi-group `XdY` | No | `bot.py` |
| `!save` | `<name> <dice>` | — | No | `bot.py` |
| `!lookup` | `<query>` or `<category> <name>` | categories in `ENDPOINT_MAP` | Yes (summary) | `bot.py` |
| `!note` | `<text>` | — | No | `bot.py` |
| `!readnotes` | none | last 10 lines | No | `bot.py` |
| `!memorywipe` | none | — | Clears session | `bot.py` |
| `!explode` | none | needs GIF URL/source | No | `bot.py` |
| Mention / name / trigger | free text + optional images | channel whitelist | Yes | `bot.py` |

## Scope rules

- **Utilities** (`!help`, dice, notes, lookup, explode, memorywipe): any channel.
- **Persona chat:** if `APPROVED_CHANNELS` is set, only those IDs; otherwise unrestricted (still requires a trigger).

## Known limitations

- No slash commands or button UIs.
- Dice caps: 100 dice / group, 1000 sides.
- Journal shows only last 10 lines.
- Lookup depends on Open5e availability; Gemini summary is best-effort after the embed.
- Long Gemini replies are not split at 2000 chars in Rev 40 (Rev 26 did split) — Discord may reject oversized replies.
- Importing `bot.py` no longer auto-runs the client (`if __name__ == "__main__"` guard added for tests/tooling).
