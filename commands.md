# DabBot — commands & features

Reference for the current build (`bot.py`; revision in `VERSION`). Message matching uses a **lowercased** copy of the message for most checks, so `!Help` and `!help` behave the same.

---

## Chat commands

| Command | Description |
|--------|-------------|
| `!help` | Shows an embed with a short manual: dice, compendium lookup, and system commands. |
| `!roll …` | Rolls dice. Supports standard notation, e.g. `!roll 1d20`, `!roll 2d6+1d4`. Multiple `XdY` groups in one command are summed; details list each group. **Caps:** max 100 dice per group, max 1000 sides. **Nat 20 / nat 1** called out only on **d20** rolls. |
| `!save <name> <dice>` | Saves a **per-user** dice macro in `macros.json`. Example: `!save firebolt 2d10`. The name is stored lowercase; `!roll <name>` expands to that string. |
| `!lookup <query>` | **Smart search:** tries an exact name match across priority Open5e types, then fuzzy search (see [Lookup](#compendium-lookup) below). Replies with a “searching” line, then an **embed** from Open5e, then a **short Gemini** explanation in Russ T.’s persona (requires `GEMINI_API_KEY`). |
| `!lookup <category> <name>` | **Targeted search:** first word must be a known category (see [Categories](#lookup-categories)); rest is the search term. Tries **exact** name on that endpoint first, then **fuzzy**. Same embed + Gemini follow-up as above. |
| `!note <text>` | Appends a line to `journal.txt` with timestamp and your Discord display name. |
| `!readnotes` | Shows the **last 10 lines** of `journal.txt` in a code block (or “empty” if missing). |
| `!memorywipe` | Clears the **per-channel** Gemini chat session for this channel (starts a fresh conversation next time). |
| `!explode` | Posts the configured dab/explode **GIF URL** to the channel (no reply ping). Uses `DAB_GIF_URL` in `.env`, or resolves the image from `DAB_GIF_SOURCE_CHANNEL_ID` + `DAB_GIF_SOURCE_MESSAGE_ID`. |

---

## Compendium lookup

- **Data source:** [Open5e](https://api.open5e.com/v2/) v2 API.
- **Embed:** Built dynamically (`build_dynamic_embed`) — description plus type-specific fields (spell level/range/components, creature AC/HP/CR, gear type/rarity/damage/AC where present, class hit die, etc.).
- **Gemini:** After the embed, the bot sends a brief in-character rules summary (temperature ~0.7, system instruction from `persona.txt` + appended brevity/trigger rules).

### Auto-search priority

When you use `!lookup <name>` only (no category), endpoints are tried in this order: **spells → creatures → items → magicitems → weapons → armor → feats → conditions → classes → species** — exact match pass first, then fuzzy.

### Lookup categories

First word of a targeted lookup must be one of these keys (aliases map to the same API endpoint):

| Keys (examples) | Open5e endpoint |
|-----------------|-----------------|
| `spell`, `spells` | spells |
| `monster`, `creature`, `creatures` | creatures |
| `item`, `items` | items |
| `magicitem`, `magicitems` | magicitems |
| `weapon`, `weapons` | weapons |
| `armor` | armor |
| `feat`, `feats` | feats |
| `condition`, `conditions` | conditions |
| `class`, `classes` | classes |
| `race`, `species` | species |
| `background`, `backgrounds` | backgrounds |
| `skill`, `skills` | skills |
| `ability`, `abilities` | abilities |
| `language`, `languages` | languages |
| `rule`, `rules` | rules |
| `plane` | planes |
| `section` | sections |
| `document` | documents |
| `publisher` | publishers |
| `gamesystem` | gamesystems |
| `damagetype` | damagetypes |
| `alignment` | alignments |
| `school` | spellschools |
| `size` | sizes |
| `rarity` | itemrarities |
| `environment` | environments |
| `license` | licenses |

Examples:

- `!lookup torch` — smart search (items/spells/etc. by priority).
- `!lookup items torch` — adventuring gear “Torch” on `/v2/items/`.

---

## AI persona chat (Gemini)

**Triggers:** The bot responds with a **channel-persistent** Gemini chat when **any** of these are true:

- The message **mentions** the bot (`@…`), or  
- The message contains a **name** from `BOT_NAMES` in `.env` (default `russ t`), or  
- The message contains a **trigger word** from `TRIGGER_WORDS` in `.env` (default `clanker` — treated as an in-character slur).

**Behavior:**

- **Text + images:** If you attach images (image content types), they are sent to Gemini with your text; persona is instructed to comment in brief, artificer style.
- **Empty ping / image only:** Handled as “poked” or “analyze image.”
- **Trigger word only:** Prompted to react angrily (still briefly).
- **Brevity:** User prompt appends a request for **1–3 sentences**; system instruction includes `persona.txt` plus appended brevity and vision rules.

**Channel restrictions:**

- If `APPROVED_CHANNELS` is set in `.env`, AI replies only in those channel IDs; otherwise the bot may ping you in `MAIN_CHANNEL_ID` to move the conversation.

**Requirements:** `GEMINI_API_KEY` must be set in the project `.env` (the bot reads that file explicitly for Gemini).

---

## Other scripted behavior

| Feature | Details |
|--------|---------|
| **Startup message** | On first `on_ready`, sends a short “systems online” line to `MAIN_CHANNEL_ID`, or the first ID in `APPROVED_CHANNELS`, if configured. |
| **Logging** | INFO logs to `log.txt` and the console. |
| **Macros file** | `macros.json` — maps Discord user ID → macro name → dice string. |

---

## Configuration touchpoints (`.env`)

| Variable | Role |
|----------|------|
| `DISCORD_TOKEN` | Bot login token. |
| `GEMINI_API_KEY` | Gemini API key (from project `.env` only). |
| `MAIN_CHANNEL_ID` | Startup ping + redirect target for out-of-channel AI messages. |
| `APPROVED_CHANNELS` | Comma-separated channel IDs where the AI may reply (optional). |
| `BOT_NAMES` | Comma-separated substrings that wake the AI (default `russ t`). |
| `TRIGGER_WORDS` | Comma-separated “slur” words that wake the AI angrily (default `clanker`). |
| `DAB_GIF_URL` | Direct URL for `!explode` (optional if source message is used). |
| `DAB_GIF_SOURCE_CHANNEL_ID` / `DAB_GIF_SOURCE_MESSAGE_ID` | Fallback to pull GIF from a message attachment or embed image. |

---

## Content files

| File | Purpose |
|------|---------|
| `persona.txt` | Russ T. system persona for Gemini. |
| `journal.txt` | `!note` / `!readnotes` storage. |
| `macros.json` | Per-user dice macros from `!save`. |

---

## Not included

- No slash (`/`) commands — interaction is **plain text** in channels.
- No `discord.py` `commands.Bot` cog framework in the current script; everything above is handled in `on_message`.
