# Persona System

## Authoritative file

| Environment | Path | Notes |
|-------------|------|-------|
| **Active (dev)** | `persona.txt` at repo root | Expanded persona (~6.5 KB; better than Rev 26). **Do not overwrite with Rev 26.** |
| Stable reference | `F:\2026 Stuff\PYTHON\BOT\DabBot\persona.txt` | Read-only; copy at `docs/reference/persona-rev26.txt` |

Both are plain UTF-8 text system prompts for Russ T. The active file is a richer evolution of the same character — preserve it exactly when editing elsewhere.

## Format

Numbered sections (identity, appearance, personality/speech, knowledge, protocols, interaction guidelines). Not JSON/YAML.

## Loading

Implemented in `bot.py` → `get_system_instruction()`:

1. Read `PERSONA_FILE` (`persona.txt`) as UTF-8.
2. On `FileNotFoundError`, use a one-line fallback (`"You are a cybernetic goblin named Russ T."`) — **generic assistant behavior is not used**, but the full character is degraded. Prefer failing loudly in future hardening (see ROADMAP).
3. Append runtime technical rules (brevity, hated words from `TRIGGER_WORDS`, vision, knowledge tone).

## Where it is applied

| Path | Uses persona? |
|------|----------------|
| Channel Gemini chat | Yes — `system_instruction` at session create |
| `!lookup` AI summary | Yes — new chat with same instruction builder |
| Pure utilities (dice, notes, help, explode) | No |

## Conversation history vs persona

History does not strip the system instruction. Wiping memory (`!memorywipe`) or process restart causes a new session that reloads `persona.txt` from disk — edit persona, wipe, and re-trigger to test changes.

## Maintaining the persona

1. Edit `persona.txt` only; keep voice, rules, and brevity constraints.
2. Do not put secrets in the persona file.
3. After edits, run `!memorywipe` in Discord (or restart the bot) so new sessions load the file.
4. Unit tests cover load + append behavior without calling Gemini (`tests/test_persona.py`).
5. Compare against `docs/reference/persona-rev26.txt` if you need the shorter stable wording — do not replace active content blindly.

## Testing checklist (manual)

- Trigger via mention and via `BOT_NAMES`.
- Confirm brevity (~1–3 sentences).
- Confirm hated-word reaction using configured `TRIGGER_WORDS`.
- Attach an image and confirm vision-style commentary.
- `!lookup fireball` and confirm goblin-engineer framing in the summary.
