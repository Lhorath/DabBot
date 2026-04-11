# Russ T — DabBot (Discord)

**Codename:** *The Visual Artificer*  
**Revision:** 40

Python Discord bot (`bot.py`) with installer helpers: dice, Open5e lookup, a shared journal, and a Gemini-powered “Russ T.” persona (`persona.txt`). Configure tokens and options in `.env`; do not commit secrets (see `.gitignore`).

**Repository:** [github.com/Lhorath/DabBot](https://github.com/Lhorath/DabBot)

For categories, env tuning, and edge cases, see [commands.md](commands.md).

---

## Project analysis (current tree)

| Area | What the code does |
|------|---------------------|
| **Runtime** | Single file `bot.py`: `discord.Client` + `on_message` (no `commands` extension, no slash commands). |
| **Config** | `python-dotenv` loads `.env` with `override=True`. `GEMINI_API_KEY` is read **only** from that file via `dotenv_values`, so a shell-exported key is intentionally ignored (with a log warning). |
| **AI** | `google.genai` client (`gemini-2.5-flash`). Per-channel `chat_sessions` dict; optional image parts via Pillow. System text = `persona.txt` plus appended brevity / trigger / vision rules. |
| **Open5e** | HTTP GET to `https://api.open5e.com/v2/` with 3s timeout. Targeted lookup maps the first token through `ENDPOINT_MAP`; auto lookup uses exact-then-fuzzy passes over `PRIORITY_SEARCH` (spells → creatures → items → …). |
| **Lookup + AI** | After a hit, `build_dynamic_embed` posts a bronze-themed embed; a **separate** short Gemini completion summarizes rules in character (not the main channel session). |
| **Persistence** | `journal.txt` (notes), `macros.json` (per-user dice names), `log.txt` (file + console logging). Chat sessions are memory-only. |
| **Install / launch** | `installer.py` runs `pip install -r requirements.txt`, seeds empty `macros.json` / `journal.txt` if missing, reminds about `.env` and `persona.txt`. `starter.bat` sanity-checks `bot.py` and runs `python bot.py`. |

**Dependencies** (`requirements.txt`): `discord.py`, `google-genai`, `python-dotenv`, `Pillow`, `requests`.

---

## Requirements

- Python **3.12+** recommended (3.x generally)
- Discord bot token and (for AI) a Gemini API key — keep both out of version control

---

## Quick start

1. Run `python installer.py` (or `pip install -r requirements.txt`).
2. Copy [`.env.example`](.env.example) to `.env` and set `DISCORD_TOKEN` and `GEMINI_API_KEY` (and optional channel IDs — see below).
3. Keep `persona.txt` for full character behavior.
4. Run `python bot.py` or double-click `starter.bat` (Windows).

In the Discord Developer Portal, enable **Message Content Intent** for the bot.

---

## What it is

DabBot (“Russ T.”) is a single-process bot that combines:

- Text-command utilities (dice, macros, shared journal, compendium lookup).
- A **channel-scoped** Gemini chat driven by `persona.txt`.
- [Open5e](https://api.open5e.com/v2/) for D&D 5e reference data.

There are no slash commands; everything is plain messages in channels.

**Utilities vs persona (channels):** Dice, notes, lookup, `!help`, `!explode`, and related commands work in **any** channel. The Russ T. persona (mentions, `BOT_NAMES`, `TRIGGER_WORDS`, images) is limited to **`APPROVED_CHANNELS` only when that list is set** in `.env`. If `APPROVED_CHANNELS` is empty, persona chat is not restricted by channel.

---

## Architecture

**Entry:** `bot.py` loads `.env` (`override=True`), builds a Gemini client if a key is present, registers `on_ready` / `on_message`, then `bot.run(DISCORD_TOKEN)`.

**Message pipeline (order matters):**

1. Ignore the bot’s own messages.
2. Normalize `message.content` to lowercase for command matching.
3. Handle utilities: `!help`, `!explode`, `!save`, `!roll`, `!lookup`, `!note`, `!readnotes`, `!memorywipe` — each returns early.
4. Else check AI triggers: bot mention **or** substring in `BOT_NAMES` **or** in `TRIGGER_WORDS`.
5. If `APPROVED_CHANNELS` is set and the channel is not listed, redirect to `MAIN_CHANNEL_ID` (if set) and stop.
6. If Gemini is not configured, reply with an error.
7. Else use or create `chat_sessions[channel_id]`, optionally attach images (PIL), send to Gemini.

**State & files:**

| Piece | Role |
|--------|------|
| `chat_sessions` | In-memory per channel; lost on restart. `!memorywipe` clears one channel. |
| `journal.txt` | `!note` / `!readnotes` (last 10 lines). |
| `macros.json` | Per-user dice shortcuts. |
| `log.txt` | File + console logging. |
| `persona.txt` | Gemini system prompt (optional; code has a tiny fallback). |

---

## Environment variables (`.env`)

| Variable | Required | Purpose |
|----------|----------|---------|
| `DISCORD_TOKEN` | Yes | Bot login |
| `GEMINI_API_KEY` | For AI | In **`.env` only** (not shell) |
| `MAIN_CHANNEL_ID` | No | Startup message; redirect for AI in wrong channel |
| `APPROVED_CHANNELS` | No | Comma-separated channel IDs where AI may reply |
| `BOT_NAMES` | No | Substrings that wake the AI (default: `russ t`) |
| `TRIGGER_WORDS` | No | “Slur” triggers (default: `clanker`) |
| `DAB_GIF_URL` | No | Direct URL for `!explode` |
| `DAB_GIF_SOURCE_CHANNEL_ID` / `DAB_GIF_SOURCE_MESSAGE_ID` | No | Fallback GIF from a message |

---

## Features at a glance

- **`!help`, `!roll`, `!lookup`** use **Discord embeds** (bronze-themed cards with fields) instead of plain text for those flows.
- **`!lookup`** — Open5e data as an embed, then a short Gemini “goblin engineer” take on the mechanics.
- **Persistence** — `!note` / `!readnotes` append to `journal.txt`; `!save` / `!roll [name]` store dice strings in `macros.json` (survive restarts).

### Quick command reference

| Area | Commands |
|------|----------|
| Dice (any channel) | `!roll 1d20`, `!roll 2d6 1d4`, `!save sword 2d6`, `!roll sword` |
| Logbook (any channel) | `!note …`, `!readnotes` (last 10 lines) |
| Compendium (any channel) | `!lookup …` — embed + AI summary (needs Gemini) |
| System | `!help`, `!memorywipe`, `!explode` |
| Persona | `@Bot`, name match, or `TRIGGER_WORDS`; image attachments analyzed when present |

Full reference: [commands.md](commands.md).

---

## Repository layout

| Path | Purpose |
|------|---------|
| `bot.py` | All bot logic |
| `installer.py` | pip install + seed `journal.txt` / `macros.json` |
| `starter.bat` | Windows launcher |
| `requirements.txt` | Dependencies |
| `persona.txt` | Russ T. instructions |
| `commands.md` | Command reference |
| `README.md` | This file |
| `LICENSE` | MIT |
| `.env` | **Create locally** — tokens and IDs (never commit) |
| `.env.example` | Template for `.env` (safe to commit) |

**Installer-created (if missing):** `journal.txt`, `macros.json`

`.gitignore` excludes `.env`, `log.txt`, `journal.txt`, and `macros.json` so secrets and runtime files stay local. Remove `journal.txt` / `macros.json` from `.gitignore` only if you intend to commit shared defaults.

---

## Design notes (strengths)

- Clear split between always-on utilities and gated AI persona.
- Structured Open5e flow: exact-then-fuzzy and a priority list for ambiguous queries; large `ENDPOINT_MAP` for targeted lookups.
- Embeds for help, rolls, and lookups.
- Gemini key tied to `.env` reduces accidental use of a global env key.
- Invalid Gemini key errors point users to Google AI Studio.

---

## Known gaps & tech debt

- **Unused imports** in `bot.py`: `asyncio`, `typing.List`.
- **Silent `except`:** `!save`, `!note`, `!readnotes`, `save_macros` can fail without user feedback.
- **`!memorywipe`:** No reply when there was nothing to clear.
- **Attachments:** Rare risk if `content_type` is missing before `.startswith('image')`.
- **Journal:** One shared file for the whole server — fine for small groups; weak for scale/privacy.
- **Concurrency:** No locks on sessions or macro writes (usually fine at low traffic).

**Security:** Keep `.env` out of git. Treat `journal.txt` / `macros.json` as operational data.

---

## Optional future work

- Remove unused imports; guard attachment `content_type`.
- Log and surface errors instead of bare `pass` where it matters.
- Consider `discord.ext.commands` or slash commands if the surface grows.

---

## License

See [LICENSE](LICENSE) (MIT).
