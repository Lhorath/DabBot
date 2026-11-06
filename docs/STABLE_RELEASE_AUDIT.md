# Stable Release Audit

**Stable path (read-only reference):** `F:\2026 Stuff\PYTHON\BOT\DabBot`  
**Audit date:** 2026-10-30  
**Stable label:** DabBot Rev 26 — “The Visual Artificer”  
**Development baseline (this repo):** Revision 40 (already present; **not** replaced by Rev 26)

> The stable directory was inspected only. No files there were modified, deleted, or written.

---

## 1. Snapshot

| Item | Stable (Rev 26) |
|------|-----------------|
| Layout | Flat single-folder app |
| Entry point | `bot.py` (also launched by `starter.bat`) |
| Installer | `installer.py` |
| Python | Documented as 3.12+ in `manifest.md` |
| Discord library | `discord.py` (unpinned in `requirements.txt`) |
| Gemini SDK | `google-genai` via `google.genai` / `google.genai.types` |
| Model | `gemini-2.5-flash` |
| Persona file | `persona.txt` (~2.6 KB, 43 lines) |
| Secrets | `.env` (never copied; keys listed below) |
| Docs in stable | `manifest.md` only |

### Stable file inventory

| File | Role |
|------|------|
| `bot.py` | All bot logic (commands, AI, embeds) |
| `installer.py` | pip install + seed `journal.txt` / `macros.json` |
| `starter.bat` | Windows launcher |
| `requirements.txt` | Runtime dependencies |
| `persona.txt` | Russ T. system prompt |
| `.env` | Secrets & channel/trigger config |
| `manifest.md` | Rev 26 project manifesto |
| `journal.txt` | Runtime journal (seeded) |
| `macros.json` | Runtime macros DB |
| `log.txt` | Runtime log |
| `.gitattributes` | LF normalization |

Reference copies (non-secret) stored under `docs/reference/` in this workspace.

---

## 2. Dependencies (`requirements.txt`)

```
discord.py
google-genai
python-dotenv
Pillow
requests
```

Versions are **unpinned**. Development workspace matches this list for runtime; test tooling is in `requirements-dev.txt` only.

---

## 3. Environment variables (names only)

Discovered from stable `.env` structure and `bot.py`:

| Variable | Purpose |
|----------|---------|
| `DISCORD_TOKEN` | Discord bot token |
| `GEMINI_API_KEY` | Google Gemini API key |
| `MAIN_CHANNEL_ID` | “Home” channel for redirects |
| `APPROVED_CHANNELS` | Comma-separated AI chat whitelist |
| `BOT_NAMES` | Name substrings that wake the persona |
| `TRIGGER_WORDS` | Words that wake an angry reply |

Rev 40 (dev) additionally uses `DAB_GIF_URL`, `DAB_GIF_SOURCE_CHANNEL_ID`, `DAB_GIF_SOURCE_MESSAGE_ID` for `!explode`.

---

## 4. Architecture (stable Rev 26)

Single module `bot.py`:

1. Load `.env` (`python-dotenv`).
2. Configure logging to `log.txt` + console.
3. Create `google.genai.Client` and `discord.Client` (message content intent).
4. `on_message` routes **global utilities** first, then **AI persona** (channel-gated).
5. Per-channel Gemini chat sessions in `chat_sessions` dict; `!memorywipe` clears one channel.
6. Persona loaded by `get_system_instruction()` from `persona.txt`, with appended technical rules (brevity, hated words, vision, knowledge tone).

Open5e usage in Rev 26: legacy search URLs for **spells** then **monsters** only (`api.open5e.com/spells/`, `/monsters/`).

---

## 5. Command inventory (stable Rev 26)

All handlers live in `bot.py` → `on_message` (no cogs / slash commands).

| Command / trigger | Aliases | Scope | Gemini? | Source |
|-------------------|---------|-------|---------|--------|
| `!help` | — | Global | No | `bot.py` |
| `!save [name] [dice]` | — | Global | No | `bot.py` |
| `!roll …` / `!roll [macro]` | — | Global | No | `bot.py` |
| `!lookup [query]` | — | Global | Yes (interpretation after embed) | `bot.py` |
| `!note [text]` | — | Global | No | `bot.py` |
| `!readnotes` | — | Global | No | `bot.py` |
| `!memorywipe` | — | Global | Clears session | `bot.py` |
| `@bot` / `BOT_NAMES` / `TRIGGER_WORDS` | — | Approved channels | Yes | `bot.py` |
| Image attachment (+ trigger) | — | Approved channels | Yes (vision) | `bot.py` |

---

## 6. Persona (stable)

- **File:** `persona.txt`
- **Format:** Plain UTF-8 text system prompt (numbered sections: identity, appearance, personality, knowledge, protocols, guidelines).
- **Loading:** `get_system_instruction()` reads file; on missing file, logs warning and falls back to a one-line default string.
- **Integration:** Passed as `system_instruction` to `types.GenerateContentConfig` for both chat sessions and one-shot `!lookup` chats.
- **History:** Channel-scoped chat sessions retain conversation history; system instruction is set at session create time.

A verbatim copy for comparison is at `docs/reference/persona-rev26.txt`. The **active** persona in this repo is the longer Revision 40 `persona.txt` (preserved; not overwritten).

---

## 7. Gemini (stable)

| Aspect | Detail |
|--------|--------|
| SDK | `google-genai` (`from google import genai`) |
| Model | `gemini-2.5-flash` |
| Chat temp | ~0.8 (persona), ~0.7 (lookup) |
| Vision | PIL `Image` parts from Discord attachments |
| Rate limit | Catches `errors.ClientError` containing `429`, sleeps 5s, retries once |
| Long replies | Splits at 2000 characters |

---

## 8. Dev workspace vs stable

| Aspect | Stable Rev 26 | Dev workspace (Rev 40) |
|--------|---------------|-------------------------|
| Open5e | v1 spells/monsters | v2 multi-endpoint smart search |
| `!explode` | Absent | Present |
| Persona size | ~2.6 KB | ~6.5 KB (expanded; **kept**) |
| Startup channel message | Absent | Present |
| Gemini key loading | `os.getenv` | Prefer `.env` via `dotenv_values` |
| Docs / tests | `manifest.md` only | Full `docs/`, `tests/`, `.env.example` |

**Provisioning policy:** Treat Rev 26 as the historical stable reference; continue development from Revision 40 already in `C:\GITHUB\DabBot`.
