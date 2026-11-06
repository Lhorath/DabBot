# Changelog

All notable changes to the **development** workspace are recorded here.  
Do not invent historical releases beyond what is known from source labels and the stable audit.

## [Revision 41] — 2026-10-30

### Added

- `VERSION` file as the single source of truth for the revision number.
- `scripts/build_release.py` (+ `build_release.ps1`) to compile a flat runnable package into `RELEASE/`.
- `RELEASE/` output directory (gitignored).
- `docs/` documentation set, `tests/`, `requirements-dev.txt`, `.editorconfig`, `scripts/setup_dev.ps1`.
- Startup guard: `if __name__ == "__main__"` with required `DISCORD_TOKEN` check.

### Changed

- Runtime strings (`!help`, startup, logs, installer) read revision from `VERSION`.
- Documented revision bumped from 40 → **41**.

### Notes

- Stable production reference remains **Rev 26** at `F:\2026 Stuff\PYTHON\BOT\DabBot` (untouched).
- Active persona remains the expanded post-40 `persona.txt` (better than Rev 26).

## [Revision 40] — Prior development baseline

Documented in source headers (`bot.py`, `installer.py`, `starter.bat`, `README.md`):

- Open5e v2 encyclopedia lookup (priority + targeted categories, including items).
- `!explode` GIF support.
- Gemini key loaded from project `.env` via `dotenv_values`.
- Startup “systems online” message.
- Expanded `persona.txt`.

Exact prior commit dates/messages are in Git history (`git log`); this section does not invent a dated release trail.

## [Rev 26] — Stable reference (“The Visual Artificer”)

Known from stable `manifest.md` / `bot.py` (January 2026):

- Embeds for `!help`, `!roll`, `!lookup`.
- Open5e spells/monsters (legacy endpoints).
- Journal + macros persistence.
- Global utilities vs approved-channel persona chat.
- Gemini 2.5 Flash chat + vision.
