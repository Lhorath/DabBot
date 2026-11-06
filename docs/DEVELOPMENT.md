# Development Guide

## Prerequisites

- Python 3.12+ (verified locally with 3.12.10)
- Git
- Discord bot token + Gemini key for live runs (not required for unit tests)

## Virtual environment

```powershell
cd C:\GITHUB\DabBot
.\scripts\setup_dev.ps1
.\.venv\Scripts\Activate.ps1
```

Or manually:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Runtime-only install: `pip install -r requirements.txt`.

## Configuration

```powershell
copy .env.example .env
# Edit .env — never commit secrets
```

## Run the bot

```powershell
python bot.py
# or
.\starter.bat
```

## Revision number

Edit the root [`VERSION`](../VERSION) file (integer only). `bot.py` and `installer.py` read it at runtime. After bumping, update `CHANGELOG.md` and rebuild the release package.

## Build a release package

Produces a clean flat copy under `RELEASE/` (gitignored — never commit secrets or this folder):

```powershell
python scripts\build_release.py
# or
.\scripts\build_release.ps1
```

Included: `VERSION`, `bot.py`, `installer.py`, `starter.bat`, `requirements.txt`, `persona.txt`, `.env.example`, `commands.md`, `LICENSE`, `README.md`, plus generated `MANIFEST.md`.

## Tests

```powershell
pytest
```

Tests mock Discord/Gemini and must not require live credentials. They import helpers from `bot.py` after patching the Gemini client constructor where needed.

## Conventions

- Prefer small, focused changes in `bot.py` over premature package splits.
- Keep `persona.txt` authoritative — never “summarize” it into code.
- Bump `VERSION` when cutting a release; do not hardcode revision strings in Python.
- Match existing dependency pins policy (currently unpinned names matching stable).
- Log errors; do not print secrets.
- New text commands: add a branch near other utilities in `on_message`, update `!help` embed, and update `commands.md` + `docs/COMMANDS.md`.
- Never commit `RELEASE/` or `.env`.

## Adding a command

1. Add an early-return branch in `on_message` (before AI trigger logic) if it is a utility.
2. Update the `!help` embed fields.
3. Document in `commands.md` / `docs/COMMANDS.md`.
4. Add a unit test for any pure helper you introduce.

## Adding a service

If logic grows (e.g., Open5e client), extract functions into a new module under a `bot/` package only when reuse justifies it. Until then, keep helpers in `bot.py` next to their callers.

## Stable release directory

`F:\2026 Stuff\PYTHON\BOT\DabBot` is **read-only**. Never install venvs, edit files, or commit there from this workflow.
