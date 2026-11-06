# Roadmap

## Existing features (shipped)

- Dice + per-user macros
- Journal notes
- Open5e v2 smart / targeted lookup + embeds
- Gemini persona chat + vision
- Channel whitelist for AI
- `!explode` GIF
- Installer + Windows launcher
- Dev docs, `.env.example`, pytest foundation

## Current technical limitations

- Monolithic `bot.py` (harder to unit-test Discord event paths end-to-end).
- Unpinned dependency versions (reproducibility risk).
- Missing persona file falls back to a thin default instead of refusing AI.
- Rev 40 dropped explicit Gemini 429 retry and 2000-char reply splitting present in Rev 26.
- Hard-coded default Discord message IDs for GIF fallback.
- No CI workflow in-repo yet.
- Open5e / Gemini require network; failures are best-effort.

## Development opportunities

1. Reintroduce 429 backoff and Discord message chunking from Rev 26.
2. Fail closed when `persona.txt` is missing (no silent thin fallback for AI paths).
3. Pin dependency versions after a compatibility smoke test.
4. Optional extract of Open5e + Gemini helpers into modules without behavior change.
5. GitHub Actions: `pytest` on push.
6. Stricter startup validation (parse channel IDs, warn on empty `APPROVED_CHANNELS` when intended).

## Future improvements (ideas only)

- Slash-command dual interface (keep text commands).
- Persistent conversation store (opt-in) beyond RAM.
- Admin-only `!memorywipe` / macro management.
- Richer journal commands (search, clear with confirm).

Do not treat items in this file as implemented.
