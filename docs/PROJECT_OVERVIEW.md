# Project Overview — DabBot

DabBot is a Python Discord bot that pairs tabletop utility commands with a Gemini-powered character persona named **Russ T.** (cybernetic goblin artificer).

## Purpose

- Give D&D / Discord communities dice tools, a shared journal, and Open5e rule lookups without leaving chat.
- Keep AI replies consistently in character via `persona.txt`.
- Keep utility commands usable in any channel while optionally restricting persona chat to approved channels.

## What exists today (see `VERSION`; currently Revision 41)

- Plain-text commands in `on_message` (no slash-command framework).
- Dice rolling with per-user macros (`macros.json`).
- Open5e **v2** encyclopedia lookup with embed + short Gemini summary.
- Journal notes (`journal.txt`).
- Channel-scoped Gemini conversations with optional image vision.
- `!explode` GIF helper.
- Windows installer (`installer.py`) and launcher (`starter.bat`).

## What this is not

- Not a multi-service microservice architecture.
- Not a cog/`commands.Bot` Discord extension project (single `bot.py`).
- Not a greenfield rewrite — the development tree continues Revision 40; stable Rev 26 remains a read-only reference.
