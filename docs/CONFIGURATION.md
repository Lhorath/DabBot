# Configuration

## Files

| File | Committed? | Role |
|------|------------|------|
| `.env.example` | Yes | Template with placeholders |
| `.env` | **No** (gitignored) | Real secrets & IDs |
| `persona.txt` | Yes | Personality (not a secret) |
| `macros.json` / `journal.txt` / `log.txt` | No | Runtime data |

## Setup

```bash
copy .env.example .env   # Windows
# edit .env — never commit it
python bot.py
```

## Variables

| Name | Required | Notes |
|------|----------|-------|
| `DISCORD_TOKEN` | **Yes** | Bot exits on startup if missing |
| `GEMINI_API_KEY` | For AI | Read from project `.env` via `dotenv_values` (shell env alone is ignored for Gemini) |
| `MAIN_CHANNEL_ID` | No | Startup message + out-of-channel AI redirect |
| `APPROVED_CHANNELS` | No | Comma-separated snowflake IDs |
| `BOT_NAMES` | No | Default `russ t` |
| `TRIGGER_WORDS` | No | Default `clanker` |
| `DAB_GIF_URL` | No | Preferred source for `!explode` |
| `DAB_GIF_SOURCE_CHANNEL_ID` | No | Fallback message channel (code has a default ID) |
| `DAB_GIF_SOURCE_MESSAGE_ID` | No | Fallback message ID (code has a default ID) |

## Discord portal

Enable **Message Content Intent** for the bot application.

## Validation

On `__main__` start:

- Missing `DISCORD_TOKEN` → critical log + exit code 1.
- Missing `GEMINI_API_KEY` → warning; utilities still run.

Do not put API keys in `persona.txt` or documentation.
