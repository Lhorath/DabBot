# Russ T. — DabBot (Discord)

> Python Discord bot combining dice rolling, Open5e D&D compendium lookup, a shared journal, and a Gemini-powered "Russ T." persona.

**Codename:** *The Visual Artificer* · **Revision:** 40

## Overview

DabBot ("Russ T.") is a single-process Python Discord bot that blends text-command utilities with a channel-scoped AI persona driven by Google Gemini. Everything is plain messages — no slash commands. For categories, env tuning, and edge cases, see [commands.md](commands.md).

## Features

- **`!roll`** — dice rolling with named macros (`!save`, `!roll [name]`)
- **`!lookup`** — Open5e D&D 5e compendium search as a Bronze-themed embed, plus a short Gemini summary in character
- **`!note` / `!readnotes`** — shared server journal
- **`!help`, `!explode`, `!memorywipe`** — utility commands
- **Russ T. persona** — Gemini chat, triggered by mention, bot name substrings, or `TRIGGER_WORDS` (channel-gated when `APPROVED_CHANNELS` is set)
- **Image analysis** — attachments analyzed via Gemini vision when present

## Requirements

- Python **3.12+** (3.x generally)
- A Discord bot token with **Message Content Intent** enabled in the Developer Portal
- A Gemini API key for AI features (optional — utilities work without it)

## Quick Start

1. Run the installer:

   ```bash
   python installer.py
   ```

   Or install manually:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy [`.env.example`](.env.example) to `.env` and set `DISCORD_TOKEN` and `GEMINI_API_KEY`.
3. Keep `persona.txt` for full character behavior.
4. Launch the bot:

   ```bash
   python bot.py
   ```

   On Windows, double-click `starter.bat`.

## Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `DISCORD_TOKEN` | Yes | Bot login |
| `GEMINI_API_KEY` | For AI | Loaded from `.env` only (not shell env) |
| `MAIN_CHANNEL_ID` | No | Startup message; redirect for AI in wrong channel |
| `APPROVED_CHANNELS` | No | Comma-separated channel IDs where AI may reply |
| `BOT_NAMES` | No | Substrings that wake the AI (default: `russ t`) |
| `TRIGGER_WORDS` | No | Trigger words (default: `clanker`) |
| `DAB_GIF_URL` | No | Direct URL for `!explode` |

## Command Reference

| Area | Commands |
|------|----------|
| Dice | `!roll 1d20`, `!roll 2d6 1d4`, `!save sword 2d6`, `!roll sword` |
| Journal | `!note …`, `!readnotes` (last 10 lines) |
| Compendium | `!lookup …` — embed + AI summary |
| System | `!help`, `!memorywipe`, `!explode` |
| Persona | `@Bot`, name match, or `TRIGGER_WORDS`; image attachments analyzed |

Full reference: [commands.md](commands.md)

## Architecture

**Message pipeline (order matters):**

1. Ignore the bot's own messages.
2. Normalize content to lowercase for command matching.
3. Handle utilities (`!help`, `!roll`, `!lookup`, `!note`, `!readnotes`, `!memorywipe`, `!explode`, `!save`) — each returns early.
4. Check AI triggers: bot mention, `BOT_NAMES` substring, or `TRIGGER_WORDS`.
5. If `APPROVED_CHANNELS` is set and channel is not listed, redirect to `MAIN_CHANNEL_ID`.
6. If Gemini is not configured, reply with an error.
7. Otherwise, use or create `chat_sessions[channel_id]`, optionally attach images, send to Gemini.

## Project Layout

| Path | Purpose |
|------|---------|
| `bot.py` | All bot logic |
| `installer.py` | pip install + seed `journal.txt` / `macros.json` |
| `starter.bat` | Windows launcher |
| `requirements.txt` | Dependencies |
| `persona.txt` | Russ T. system prompt |
| `commands.md` | Full command reference |
| `.env.example` | Template for `.env` (safe to commit) |

**Runtime files (installer-created, git-ignored):** `journal.txt`, `macros.json`, `log.txt`, `.env`

## Dependencies

`discord.py`, `google-genai`, `python-dotenv`, `Pillow`, `requests`

## License

MIT — see [LICENSE](LICENSE).  
Copyright © 2026 [MacWeb Canada](https://macweb.ca) | Professional Online Solutions.
