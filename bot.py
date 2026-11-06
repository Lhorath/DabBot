"""
DabBot — Discord utilities + Russ T. Gemini persona
===================================================
Revision number is read from the VERSION file next to this script.

Still in this build: Open5e v2 lookup (items in priority search; targeted `!lookup items …` to `/v2/items/`),
Gemini chat from `persona.txt`, channel-scoped persona when `APPROVED_CHANNELS` is set.

Author: Dack's DND Tools Project
"""

import os
import re
import logging
from pathlib import Path
import asyncio
import io
import random
import json
import requests
from datetime import datetime
from typing import Optional, Dict, Any, List

import discord
from dotenv import load_dotenv, dotenv_values
from PIL import Image
from google import genai
from google.genai import types

# ==========================================
# 1. CONFIGURATION & SETUP
# ==========================================

_ROOT = Path(__file__).resolve().parent


def _load_revision() -> str:
    try:
        return (_ROOT / "VERSION").read_text(encoding="utf-8").strip() or "41"
    except OSError:
        return "41"


REVISION = _load_revision()
REVISION_LABEL = f"Revision {REVISION}"

_ENV_PATH = _ROOT / '.env'
# override=True: values in .env win over pre-set machine/shell environment variables
load_dotenv(_ENV_PATH, override=True)
# Gemini key is read only from this .env file (not from os.environ leftovers)
_gemini_raw = dotenv_values(_ENV_PATH).get('GEMINI_API_KEY')
GEMINI_API_KEY = (_gemini_raw.strip() if _gemini_raw else '') or None
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

try:
    MAIN_CHANNEL_ID = int(os.getenv('MAIN_CHANNEL_ID', '0'))
except (TypeError, ValueError):
    MAIN_CHANNEL_ID = None

channels_env = os.getenv('APPROVED_CHANNELS', '')
APPROVED_CHANNELS = []
if channels_env:
    APPROVED_CHANNELS = [int(cid.strip()) for cid in channels_env.split(',') if cid.strip().isdigit()]

names_env = os.getenv('BOT_NAMES', 'russ t')
BOT_NAMES = [name.strip().lower() for name in names_env.split(',')]

triggers_env = os.getenv('TRIGGER_WORDS', 'clanker')
TRIGGER_WORDS = [word.strip().lower() for word in triggers_env.split(',')]

# GIF: https://discord.com/channels/1312223779954495589/1424939214952464484/1492328495668527225
DAB_GIF_URL = (os.getenv('DAB_GIF_URL') or '').strip()
try:
    DAB_GIF_SOURCE_CHANNEL_ID = int(os.getenv('DAB_GIF_SOURCE_CHANNEL_ID', '1424939214952464484'))
    DAB_GIF_SOURCE_MESSAGE_ID = int(os.getenv('DAB_GIF_SOURCE_MESSAGE_ID', '1492328495668527225'))
except (TypeError, ValueError):
    DAB_GIF_SOURCE_CHANNEL_ID = 1424939214952464484
    DAB_GIF_SOURCE_MESSAGE_ID = 1492328495668527225

PERSONA_FILE = 'persona.txt'
JOURNAL_FILE = 'journal.txt'
MACROS_FILE = 'macros.json'
LOG_FILE = 'log.txt'
MODEL_NAME = 'gemini-2.5-flash'
EMBED_COLOR = 0xcd7f32

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
logging.getLogger().addHandler(console_handler)

if not GEMINI_API_KEY and os.environ.get('GEMINI_API_KEY'):
    logging.warning(
        'GEMINI_API_KEY is set in the process environment but ignored; '
        'this bot uses only %s for Gemini. Put the key there and restart.',
        _ENV_PATH,
    )
elif GEMINI_API_KEY:
    logging.info('Gemini API key loaded from %s', _ENV_PATH)
else:
    logging.warning('GEMINI_API_KEY missing or empty in %s', _ENV_PATH)

try:
    client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    logging.critical(f"Failed to initialize Gemini Client: {e}")
    client = None

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)
chat_sessions = {}
_dab_gif_url_cache: Optional[str] = None
_startup_message_sent = False

# ==========================================
# 2. API ENDPOINT MAPPING
# ==========================================

API_BASE = "https://api.open5e.com/v2/"

ENDPOINT_MAP = {
    "spell": "spells", "spells": "spells",
    "monster": "creatures", "creature": "creatures", "creatures": "creatures",
    "item": "items", "items": "items",  # <--- Targets /v2/items/
    "magicitem": "magicitems", "magicitems": "magicitems", # <--- Targets /v2/magicitems/
    "weapon": "weapons", "weapons": "weapons",
    "armor": "armor",
    "feat": "feats", "feats": "feats",
    "condition": "conditions", "conditions": "conditions",
    "class": "classes", "classes": "classes",
    "race": "species", "species": "species",
    "background": "backgrounds", "backgrounds": "backgrounds",
    "skill": "skills", "skills": "skills",
    "ability": "abilities", "abilities": "abilities",
    "language": "languages", "languages": "languages",
    "rule": "rules", "rules": "rules",
    "plane": "planes",
    "section": "sections",
    "document": "documents",
    "publisher": "publishers",
    "gamesystem": "gamesystems",
    "damagetype": "damagetypes",
    "alignment": "alignments",
    "school": "spellschools",
    "size": "sizes",
    "rarity": "itemrarities",
    "environment": "environments",
    "license": "licenses"
}

# Scan these first (Most common lookups)
# Added "items" so "!lookup torch" works
PRIORITY_SEARCH = [
    "spells", "creatures", "items", "magicitems", "weapons", "armor", "feats", "conditions", "classes", "species"
]

# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================

def get_system_instruction() -> str:
    try:
        with open(PERSONA_FILE, 'r', encoding='utf-8') as f:
            base_persona = f.read()
    except FileNotFoundError:
        base_persona = "You are a cybernetic goblin named Russ T."

    formatted_triggers = ", ".join(TRIGGER_WORDS)
    technical_rules = f"""

    (APPENDED — OVERRIDES NOTHING, BUT OBEY THESE)
    - BREVITY: Keep responses SHORT. 2-3 sentences max.
    - HATED WORDS: The words "{formatted_triggers}" are racial slurs.
    - VISION: Analyze images via cybernetic eye.
    - KNOWLEDGE: Explain rules like a goblin engineer (combustion, mechanics, yield).
    """
    return base_persona + technical_rules

def format_gemini_user_error(exc: BaseException) -> str:
    text = str(exc).lower()
    if any(s in text for s in ('api key expired', 'api_key_invalid', 'api key invalid')):
        return (
            '⚠️ **Gemini API key is invalid or expired.** '
            'Create a new key at [Google AI Studio](https://aistudio.google.com/apikey), set `GEMINI_API_KEY` in `.env`, and restart the bot.'
        )
    return f'⚠️ Error: {exc}'

def load_macros() -> Dict[str, Dict[str, str]]:
    if not os.path.exists(MACROS_FILE): return {}
    try:
        with open(MACROS_FILE, 'r') as f: return json.load(f)
    except json.JSONDecodeError: return {}

def save_macros(data: Dict[str, Dict[str, str]]) -> None:
    try:
        with open(MACROS_FILE, 'w') as f: json.dump(data, f, indent=4)
    except Exception: pass

async def resolve_dab_gif_url() -> Optional[str]:
    """CDN URL from DAB_GIF_URL or the attachment on the configured source message."""
    global _dab_gif_url_cache
    if _dab_gif_url_cache:
        return _dab_gif_url_cache
    if DAB_GIF_URL:
        _dab_gif_url_cache = DAB_GIF_URL
        return _dab_gif_url_cache
    try:
        ch = bot.get_channel(DAB_GIF_SOURCE_CHANNEL_ID)
        if ch is None:
            ch = await bot.fetch_channel(DAB_GIF_SOURCE_CHANNEL_ID)
        src = await ch.fetch_message(DAB_GIF_SOURCE_MESSAGE_ID)
        if src.attachments:
            _dab_gif_url_cache = src.attachments[0].url
            return _dab_gif_url_cache
        for emb in src.embeds:
            if emb.image and emb.image.url:
                _dab_gif_url_cache = emb.image.url
                return _dab_gif_url_cache
    except Exception as e:
        logging.warning(f"resolve_dab_gif_url: {e}")
    return None

def fetch_from_api(endpoint: str, query: str, exact_match: bool = False) -> Optional[Dict[str, Any]]:
    """
    Performs the HTTP request.
    If exact_match is True, it uses the ?name__iexact filter (High Precision).
    If False, it uses ?search (Fuzzy).
    """
    try:
        if exact_match:
            # "Torch" -> Only returns "Torch", not "Torch of Night"
            url = f"{API_BASE}{endpoint}/?name__iexact={query}"
        else:
            # Fuzzy Search
            url = f"{API_BASE}{endpoint}/?search={query}&limit=1"

        response = requests.get(url, timeout=3)

        if response.status_code == 200:
            data = response.json()
            if data.get('count', 0) > 0:
                return {"type": endpoint, "data": data['results'][0]}
    except requests.RequestException:
        pass
    return None

def query_open5e_smart(query_text: str) -> Optional[Dict[str, Any]]:
    """
    Two-Phase Search Logic.
    """
    parts = query_text.split(" ", 1)
    first_word = parts[0].lower()

    # --- STRATEGY 1: USER SPECIFIED CATEGORY (e.g. "!lookup items torch") ---
    if first_word in ENDPOINT_MAP and len(parts) > 1:
        target_endpoint = ENDPOINT_MAP[first_word]
        search_term = parts[1]

        # Try Exact first (e.g. find "Torch" specifically)
        result = fetch_from_api(target_endpoint, search_term, exact_match=True)
        if result: return result

        # Fallback to fuzzy
        return fetch_from_api(target_endpoint, search_term, exact_match=False)

    # --- STRATEGY 2: SMART AUTO-SEARCH (e.g. "!lookup torch") ---

    # PHASE 1: The "Sniper" (Check priorities for EXACT match)
    logging.info(f"Lookup Phase 1 (Exact): {query_text}")
    for endpoint in PRIORITY_SEARCH:
        result = fetch_from_api(endpoint, query_text, exact_match=True)
        if result:
            return result

    # PHASE 2: The "Net" (Check priorities for FUZZY match)
    logging.info(f"Lookup Phase 2 (Fuzzy): {query_text}")
    for endpoint in PRIORITY_SEARCH:
        result = fetch_from_api(endpoint, query_text, exact_match=False)
        if result:
            return result

    return None

def build_dynamic_embed(result: Dict[str, Any]) -> discord.Embed:
    """Creates an Embed based on whatever data we got back."""
    data = result['data']
    dtype = result['type']

    title = data.get('name', 'Unknown Entry')
    embed = discord.Embed(title=title, color=EMBED_COLOR)

    # Attempt to find Description
    desc = data.get('desc') or data.get('description') or data.get('text') or ""
    if not desc and 'actions' in data:
        desc = "*(See Actions/Statblock below)*"

    if len(desc) > 1000: desc = desc[:1000] + "..."
    embed.description = desc

    # Dynamic Fields based on Type
    if dtype == "spells":
        embed.add_field(name="Level", value=data.get('level', '?'), inline=True)
        embed.add_field(name="Range", value=data.get('range', '?'), inline=True)
        embed.add_field(name="Components", value=data.get('components', '?'), inline=True)

    elif dtype == "creatures":
        embed.add_field(name="AC", value=str(data.get('armor_class', '?')), inline=True)
        embed.add_field(name="HP", value=str(data.get('hit_points', '?')), inline=True)
        embed.add_field(name="CR", value=str(data.get('challenge_rating', '?')), inline=True)
        embed.add_field(name="Type", value=data.get('type', '?'), inline=True)

    elif dtype in ["weapons", "armor", "items", "magicitems"]:
        embed.add_field(name="Type", value=data.get('type', '?'), inline=True)
        embed.add_field(name="Rarity", value=data.get('rarity', '-'), inline=True)
        if 'damage_dice' in data:
            embed.add_field(name="Damage", value=data['damage_dice'], inline=True)
        if 'ac_string' in data:
            embed.add_field(name="AC", value=data['ac_string'], inline=True)

    elif dtype == "classes":
        embed.add_field(name="Hit Die", value=data.get('hit_dice', '?'), inline=True)

    embed.set_footer(text=f"Open5e v2 ({dtype}) • Russ T. Interpretation Below")
    return embed

# ==========================================
# 4. BOT EVENTS
# ==========================================

@bot.event
async def on_ready():
    global _startup_message_sent
    logging.info('=' * 40)
    logging.info(f' DabBot {REVISION_LABEL} is ONLINE')
    logging.info(' System: Encyclopedia mode (Open5e + Gemini persona)')
    logging.info('=' * 40)

    if _startup_message_sent:
        return
    target_id = MAIN_CHANNEL_ID or (APPROVED_CHANNELS[0] if APPROVED_CHANNELS else None)
    if not target_id:
        logging.warning('Startup message skipped: set MAIN_CHANNEL_ID or APPROVED_CHANNELS in .env')
        _startup_message_sent = True
        return
    try:
        ch = bot.get_channel(target_id)
        if ch is None:
            ch = await bot.fetch_channel(target_id)
        if ch is not None:
            await ch.send(
                f'*[Systems online]* DabBot {REVISION_LABEL} — encyclopedia mode. `!help` for the manual.'
            )
        else:
            logging.warning(f'Startup message: channel {target_id} not found')
    except Exception as e:
        logging.warning(f'Startup message failed: {e}')
    _startup_message_sent = True

@bot.event
async def on_message(message):
    if message.author == bot.user: return
    msg_content = message.content.strip().lower()
    user_id = str(message.author.id)

    # --- GLOBAL UTILITIES ---

    if msg_content == "!help":
        embed = discord.Embed(title=f"🛠️ RUSS T. MANUAL ({REVISION_LABEL})", color=EMBED_COLOR)
        if bot.user.avatar: embed.set_thumbnail(url=bot.user.avatar.url)
        embed.add_field(name="🎲 DICE", value="`!roll 1d20`\n`!save sword 2d6`", inline=False)
        embed.add_field(name="🔎 COMPENDIUM", value="`!lookup [name]` (Auto-search)\n`!lookup [category] [name]` (Targeted)", inline=False)
        embed.add_field(name="🤖 SYSTEM", value="`!memorywipe`\n`!explode` (GIF)\n`@Russ T.` (Chat)", inline=False)
        await message.reply(embed=embed)
        return

    if msg_content == "!explode":
        url = await resolve_dab_gif_url()
        if url:
            await message.channel.send(url)
        else:
            await message.reply(
                "*[Static]* Can't load that GIF. Put the CDN link in `.env` as `DAB_GIF_URL=...`, "
                "or let the bot access the channel from the original message."
            )
        return

    if msg_content.startswith("!save "):
        try:
            parts = message.content.split(" ", 2)
            if len(parts) < 3:
                await message.reply("Usage: `!save [name] [dice]`")
                return
            macro_name = parts[1].lower()
            macro_dice = parts[2].lower()
            macros = load_macros()
            if user_id not in macros: macros[user_id] = {}
            macros[user_id][macro_name] = macro_dice
            save_macros(macros)
            await message.reply(f"💾 **Saved:** `{macro_name}` → `{macro_dice}`")
        except Exception: pass
        return

    if msg_content.startswith("!roll"):
        raw_args = msg_content.replace("!roll", "").strip()
        macros = load_macros()
        macro_used = False
        if user_id in macros and raw_args in macros[user_id]:
            original = raw_args
            raw_args = macros[user_id][raw_args]
            macro_used = True
        try:
            dice_pattern = r'(\d+)\s*[dD]\s*(\d+)'
            matches = re.findall(dice_pattern, raw_args)
            if not matches:
                await message.reply("*[Gears Grind]* Unknown dice.")
                return
            total_sum = 0
            details = ""
            crit = ""
            for num_str, sides_str in matches:
                num = int(num_str)
                sides = int(sides_str)
                if num > 100: num = 100
                if sides > 1000: sides = 1000
                rolls = [random.randint(1, sides) for _ in range(num)]
                total_sum += sum(rolls)
                details += f"**{num}d{sides}**: `{rolls}`\n"
                if sides == 20:
                    if 20 in rolls: crit += " **(NAT 20!)**"
                    if 1 in rolls: crit += " *(CRIT FAIL)*"
            embed = discord.Embed(title=f"🎲 Result: {total_sum} {crit}", description=details, color=EMBED_COLOR)
            if macro_used: embed.set_footer(text=f"Macro: {original}")
            await message.reply(embed=embed)
        except Exception: await message.reply("*[Sparks]* Calculation error.")
        return

    # --- COMPENDIUM LOOKUP ---
    if msg_content.startswith("!lookup "):
        query = msg_content.replace("!lookup", "").strip()
        await message.reply(f"*Accessing archives... Searching for '{query}'...*")

        result = query_open5e_smart(query)

        if not result:
            await message.reply(f"*[Smoke]* No data found on '{query}'. Try specifying a category (e.g., `!lookup item {query}`).")
            return

        try:
            embed = build_dynamic_embed(result)
            await message.reply(embed=embed)
        except Exception as e:
            logging.error(f"Embed Error: {e}")
            await message.reply(f"Found '{query}' in {result['type']}, but display failed.")

        if client:
            try:
                async with message.channel.typing():
                    lookup_chat = client.chats.create(
                        model=MODEL_NAME,
                        config=types.GenerateContentConfig(temperature=0.7, system_instruction=get_system_instruction())
                    )
                    data = result['data']
                    context = data.get('desc') or data.get('description') or str(data.get('actions')) or "No detailed data."
                    prompt = f"Official rule for '{data.get('name')}': {context[:1500]}. Explain mechanics briefly in goblin persona."
                    response = lookup_chat.send_message(prompt)
                    await message.reply(response.text)
            except Exception as e:
                logging.warning(f"Lookup Gemini: {e}")
                await message.reply(format_gemini_user_error(e))
        return

    if msg_content.startswith("!note "):
        try:
            with open(JOURNAL_FILE, 'a', encoding='utf-8') as f:
                f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {message.author.name}: {message.content[6:]}\n")
            await message.reply("*[Scribbling]* Note added.")
        except Exception: pass
        return

    if msg_content == "!readnotes":
        try:
            if not os.path.exists(JOURNAL_FILE):
                await message.reply("*[Dust]* Empty.")
                return
            with open(JOURNAL_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                await message.reply(f"**--- JOURNAL ---**\n```{''.join(lines[-10:])}```")
        except Exception: pass
        return

    if msg_content == "!memorywipe":
        if message.channel.id in chat_sessions:
            del chat_sessions[message.channel.id]
            await message.reply("*[Static]* RAM purged.")
        return

    # --- AI PERSONA ---
    content_lower = message.content.lower()
    if not (bot.user in message.mentions or any(n in content_lower for n in BOT_NAMES) or any(t in content_lower for t in TRIGGER_WORDS)):
        return

    if APPROVED_CHANNELS and message.channel.id not in APPROVED_CHANNELS:
        if MAIN_CHANNEL_ID:
            c = bot.get_channel(MAIN_CHANNEL_ID)
            if c: await c.send(f"Oi {message.author.mention}! Go to {c.mention}!")
        return

    if not client:
        await message.reply("*[Static]* Gemini not configured — set `GEMINI_API_KEY` in `.env`.")
        return

    try:
        async with message.channel.typing():
            if message.channel.id not in chat_sessions:
                chat_sessions[message.channel.id] = client.chats.create(
                    model=MODEL_NAME, config=types.GenerateContentConfig(temperature=0.8, system_instruction=get_system_instruction())
                )
            chat = chat_sessions[message.channel.id]
            clean_text = re.sub(f'<@!?{bot.user.id}>', '', message.content).strip()
            parts = []
            if message.attachments:
                for a in message.attachments:
                    if a.content_type.startswith('image'):
                        parts.append(Image.open(io.BytesIO(await a.read())))

            if clean_text: parts.append(clean_text + " (Respond in 1-3 sentences max)")
            elif any(t in content_lower for t in TRIGGER_WORDS): parts.append(f"User muttered slur '{message.content}'. React angrily.")
            elif parts: parts.append("Analyze image. Be brief.")
            else: parts.append("User poked you.")

            response = chat.send_message(parts)
            await message.reply(response.text)
    except Exception as e:
        logging.error(f"Crash: {e}")
        await message.reply(format_gemini_user_error(e))

if __name__ == "__main__":
    if not DISCORD_TOKEN:
        logging.critical("DISCORD_TOKEN is missing! Check your .env file.")
        raise SystemExit(1)
    if not GEMINI_API_KEY:
        logging.warning(
            "GEMINI_API_KEY is missing. Utility commands will work; "
            "AI chat and !lookup Gemini summaries will not."
        )
    bot.run(DISCORD_TOKEN)
