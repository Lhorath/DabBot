# Architecture

## Runtime shape

```text
Discord Gateway
      │
      ▼
 discord.Client (bot.py)
      │
      ├─ on_ready → optional startup message
      │
      └─ on_message
            ├─ Global utilities (!help, !roll, !save, !lookup, !note, …)
            │       └─ !lookup → Open5e HTTP → embed → optional Gemini one-shot
            └─ AI triggers (mention / BOT_NAMES / TRIGGER_WORDS)
                    └─ channel whitelist check → Gemini chat session
```

## Module map

| Area | Location |
|------|----------|
| Revision number | `VERSION` (read by `bot.py` / `installer.py`) |
| Entry / Discord client | `bot.py` |
| Env & constants | top of `bot.py` |
| Release packager | `scripts/build_release.py` → `RELEASE/` |
| Persona prompt builder | `get_system_instruction()` |
| Macros I/O | `load_macros` / `save_macros` |
| Open5e client | `ENDPOINT_MAP`, `fetch_from_api`, `query_open5e_smart`, `build_dynamic_embed` |
| GIF resolve | `resolve_dab_gif_url` |
| Gemini error UX | `format_gemini_user_error` |
| Install / seed files | `installer.py` |
| Persona content | `persona.txt` |
| Secrets | `.env` (from `.env.example`) |

The codebase is intentionally **monolithic**. Do not restructure into packages solely for style unless a feature requires it.

## Data flow — persona chat

1. Trigger detected on a message.
2. If `APPROVED_CHANNELS` is non-empty and channel is not listed → optional redirect via `MAIN_CHANNEL_ID`; no AI reply.
3. Ensure `chat_sessions[channel_id]` exists: `client.chats.create(model=MODEL_NAME, config=… system_instruction=get_system_instruction())`.
4. Build message parts (optional PIL images + cleaned text / soft prompt).
5. `chat.send_message(parts)` → reply in Discord.

Sessions live in process memory only. Restart or `!memorywipe` clears them. Persona text is re-read when a **new** session is created.

## Logging

- File: `log.txt`
- Also mirrored to console
- Level: INFO

## External services

| Service | Use |
|---------|-----|
| Discord API | Gateway + message I/O |
| Google Gemini (`google-genai`) | Chat + vision + lookup summaries |
| Open5e API v2 | Compendium data for `!lookup` |
