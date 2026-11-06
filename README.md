# Russ T. — DabBot (Discord)

> Python Discord bot combining dice rolling, Open5e D&D compendium lookup, a shared journal, and a Gemini-powered "Russ T." persona.

**Codename:** *The Visual Artificer* · **Revision:** see [`VERSION`](VERSION) (currently **41**)

## Overview

DabBot ("Russ T.") is a single-process Python Discord bot that blends text-command utilities with a channel-scoped AI persona driven by Google Gemini. Everything is plain messages — no slash commands.

Further reading:

- [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md) · root [commands.md](commands.md)
- [docs/PERSONA.md](docs/PERSONA.md)
- [docs/GEMINI_INTEGRATION.md](docs/GEMINI_INTEGRATION.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/STABLE_RELEASE_AUDIT.md](docs/STABLE_RELEASE_AUDIT.md)

## Features

- **`!roll`** — dice rolling with named macros (`!save`, `!roll [name]`)
- **`!lookup`** — Open5e D&D 5e compendium search as a Bronze-themed embed, plus a short Gemini summary in character
- **`!note` / `!readnotes`** — shared server journal
- **`!help`, `!explode`, `!memorywipe`** — utility commands
- **Russ T. persona** — Gemini chat, triggered by mention, bot name substrings, or `TRIGGER_WORDS` (channel-gated when `APPROVED_CHANNELS` is set)
- **Image analysis** — attachments analyzed via Gemini vision when present

## Requirements

- Python **3.12+**
- A Discord bot token with **Message Content Intent** enabled
- A Gemini API key for AI features (optional — utilities work without it)

## Installation

```powershell
cd C:\GITHUB\DabBot
.\scripts\setup_dev.ps1
.\.venv\Scripts\Activate.ps1
```

Or:

```bash
python -m venv .venv
# activate, then:
pip install -r requirements.txt
# for tests:
pip install -r requirements-dev.txt
```

You can also run `python installer.py` for a runtime-oriented install that seeds `journal.txt` / `macros.json`.

## Environment setup

1. Copy [`.env.example`](.env.example) to `.env`.
2. Set `DISCORD_TOKEN` and (for AI) `GEMINI_API_KEY`.
3. Optionally set channel IDs and trigger lists — see [docs/CONFIGURATION.md](docs/CONFIGURATION.md).
4. Keep `persona.txt` in the project root (do not replace with generic prompts).

Never commit `.env`.

## Starting the bot

```bash
python bot.py
```

On Windows: double-click `starter.bat`.

## Tests

```bash
pytest
```

No live Discord or Gemini credentials are required for the unit suite.

## Project layout

| Path | Purpose |
|------|---------|
| `VERSION` | Current revision number (single source of truth) |
| `bot.py` | All bot logic |
| `installer.py` | pip install + seed runtime files |
| `starter.bat` | Windows launcher |
| `requirements.txt` | Runtime dependencies (aligned with stable) |
| `requirements-dev.txt` | Runtime + pytest |
| `persona.txt` | Russ T. system prompt (active) |
| `commands.md` | Full command reference |
| `docs/` | Architecture & provisioning docs |
| `tests/` | pytest foundation |
| `scripts/setup_dev.ps1` | Dev venv helper |
| `scripts/build_release.py` | Build gitignored `RELEASE/` package |
| `RELEASE/` | Output of the release builder (not committed) |

**Runtime (git-ignored):** `journal.txt`, `macros.json`, `log.txt`, `.env`

## Dependencies

`discord.py`, `google-genai`, `python-dotenv`, `Pillow`, `requests`

## Troubleshooting

| Symptom | Check |
|---------|--------|
| Bot exits immediately | `DISCORD_TOKEN` in `.env`; read `log.txt` |
| Utilities work, AI does not | `GEMINI_API_KEY` in project `.env` (not only shell env) |
| AI ignores some channels | `APPROVED_CHANNELS` whitelist |
| Persona feels wrong | Confirm `persona.txt` present; `!memorywipe` after edits |
| `!explode` fails | Set `DAB_GIF_URL` or ensure bot can read the source message |

## License

MIT — see [LICENSE](LICENSE).  
Copyright © 2026 [MacWeb Canada](https://macweb.ca) | Professional Online Solutions.
