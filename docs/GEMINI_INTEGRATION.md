# Gemini Integration

## SDK & model

| Item | Value |
|------|-------|
| Package | `google-genai` (`requirements.txt`, unpinned) |
| Import | `from google import genai` / `from google.genai import types` |
| Client | `genai.Client(api_key=GEMINI_API_KEY)` |
| Model constant | `MODEL_NAME = 'gemini-2.5-flash'` |

Do not change the model casually; document proposals in `ROADMAP.md` first.

## API key loading (Rev 40)

- Path: `.env` next to `bot.py`.
- `load_dotenv(..., override=True)` for general env.
- `GEMINI_API_KEY` specifically from `dotenv_values(_ENV_PATH)` so stray shell keys do not silently win.
- If process env has a key but `.env` does not, a warning is logged.

## Persona wiring

Every Gemini chat creation passes:

```python
types.GenerateContentConfig(
    temperature=...,  # 0.8 chat, 0.7 lookup
    system_instruction=get_system_instruction(),
)
```

`get_system_instruction()` = full `persona.txt` + appended brevity / trigger / vision / knowledge rules.

## Paths that call Gemini

1. **Persona chat** — persistent `chat_sessions[channel_id]`; multimodal parts (PIL images + text).
2. **`!lookup` summary** — fresh one-shot chat per lookup; text-only prompt with truncated rule context.

If `client` is `None` / key missing, persona path replies with a configure message; lookup still sends the Open5e embed when possible.

## Conversation history

- Held by the Gemini chat object in `chat_sessions`.
- Not written to disk.
- `!memorywipe` deletes the channel entry so the next trigger recreates a session (re-reads persona).

## Error handling

- `format_gemini_user_error()` maps invalid/expired key messages to a user-facing hint.
- Other exceptions logged and surfaced briefly.
- Rev 26 had an explicit HTTP 429 retry; Rev 40 relies on generic exception handling (429-specific retry not present — see ROADMAP).

## Proposed improvements (not implemented)

- Restore 429 retry / backoff from Rev 26.
- Split replies &gt; 2000 characters.
- Centralize Gemini calls behind a thin service module without changing prompts.
