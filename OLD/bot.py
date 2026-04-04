import os
import discord
import re
import logging
import asyncio
import io
import random
from PIL import Image
from google import genai
from google.genai import types
from google.genai import errors
from dotenv import load_dotenv

# ==========================================
# DABBOT REV 23 (Global Utilities + Restricted Persona)
# ==========================================

# --- CONFIGURATION ---
MODEL_NAME = 'gemini-2.5-flash'
PERSONA_FILE = 'persona.txt'

# 1. SETUP LOGGING
logging.basicConfig(
    filename='log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
logging.getLogger().addHandler(console_handler)

# 2. LOAD SECRETS & CONFIG
load_dotenv()
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Load Main Channel
try:
    MAIN_CHANNEL_ID = int(os.getenv('MAIN_CHANNEL_ID'))
except (TypeError, ValueError):
    MAIN_CHANNEL_ID = None
    logging.warning("MAIN_CHANNEL_ID is missing in .env!")

# Load Lists
names_env = os.getenv('BOT_NAMES', 'russ t')
BOT_NAMES = [name.strip().lower() for name in names_env.split(',')]

triggers_env = os.getenv('TRIGGER_WORDS', 'clanker')
TRIGGER_WORDS = [word.strip().lower() for word in triggers_env.split(',')]

channels_env = os.getenv('APPROVED_CHANNELS', '')
APPROVED_CHANNELS = []
if channels_env:
    APPROVED_CHANNELS = [int(cid.strip()) for cid in channels_env.split(',') if cid.strip().isdigit()]

# 3. INITIALIZE CLIENTS
client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

chat_sessions = {}

# --- HELPER: SYSTEM INSTRUCTIONS ---
def get_system_instruction():
    try:
        with open(PERSONA_FILE, 'r', encoding='utf-8') as f:
            base_persona = f.read()
    except FileNotFoundError:
        base_persona = "You are a cybernetic goblin named Russ T."

    formatted_triggers = ", ".join(TRIGGER_WORDS)
    technical_rules = f"""

    5. CRITICAL RULES:
       - BREVITY: Keep responses SHORT. 2-3 sentences max. You are busy and impatient.
       - HATED WORDS: The words "{formatted_triggers}" are racial slurs. Get angry.
       - VISION: If shown an image, analyze it through your cybernetic eye.
    """
    return base_persona + technical_rules

@bot.event
async def on_ready():
    logging.info('------------------------------------')
    logging.info(' DabBot Rev 23 is ONLINE')
    logging.info(' Mode: Global Utilities / Restricted Persona')
    logging.info('------------------------------------')

    # Startup Announcement
    if MAIN_CHANNEL_ID:
        channel = bot.get_channel(MAIN_CHANNEL_ID)
        if channel:
            try:
                # We do a silent pass or a quick print to log
                logging.info(f"Bot connected to Main Channel: {channel.name}")
            except Exception:
                pass

@bot.event
async def on_message(message):
    if message.author == bot.user: return

    msg_content = message.content.strip().lower()

    # ==================================================================
    # 1. GLOBAL UTILITY COMMANDS (Work in ANY Channel)
    # ==================================================================

    # COMMAND: !roll (e.g., !roll 4d4 1d20)
    if msg_content.startswith("!roll"):
        try:
            # REGEX: Finds patterns like "4d4", "1 d 20", "10D6"
            dice_pattern = r'(\d+)\s*[dD]\s*(\d+)'
            matches = re.findall(dice_pattern, msg_content)

            if not matches:
                await message.reply("*[Gears Grind]* Syntax error! Usage: `!roll 1d20` or `!roll 2d4 1d6`")
                return

            total_sum = 0
            details_list = []
            crit_flavor = ""

            for num_str, sides_str in matches:
                num = int(num_str)
                sides = int(sides_str)

                # Cap to prevent abuse/crashes
                if num > 100: num = 100
                if sides > 1000: sides = 1000

                rolls = [random.randint(1, sides) for _ in range(num)]
                batch_sum = sum(rolls)
                total_sum += batch_sum

                details_list.append(f"**{num}d{sides}**: `{rolls}`")

                # D20 Crit Flavor
                if sides == 20:
                    if 20 in rolls: crit_flavor += " **(NAT 20!)**"
                    if 1 in rolls: crit_flavor += " *(CRIT FAIL)*"

            breakdown = " + ".join(details_list)

            # Send result (Works globally)
            await message.reply(f"🎲 **Total: {total_sum}** {crit_flavor}\n{breakdown}")
            logging.info(f"Dice rolled by {message.author} in {message.channel.name}")

        except Exception as e:
            logging.error(f"Dice Error: {e}")
            await message.reply("*[Sparks]* My calculator jammed.")

        # STOP HERE. Do not continue to AI check.
        return

    # COMMAND: !memorywipe
    if msg_content == "!memorywipe":
        if message.channel.id in chat_sessions:
            del chat_sessions[message.channel.id]
            await message.reply("*[Static Hiss]* RAM purged.")
            logging.info(f"Memory wiped in {message.channel.name}")
        else:
            await message.reply("*[Click]* RAM already empty.")
        return


    # ==================================================================
    # 2. AI PERSONA TRIGGERS (Restricted to Approved Channels)
    # ==================================================================

    # Check Triggers
    content_lower = message.content.lower()
    is_pinged = bot.user in message.mentions
    is_named = any(name in content_lower for name in BOT_NAMES)
    is_slurred = any(word in content_lower for word in TRIGGER_WORDS)

    if not (is_pinged or is_named or is_slurred):
        return

    # Check Channel Whitelist
    # If the whitelist exists, AND we are in the wrong channel...
    if APPROVED_CHANNELS and message.channel.id not in APPROVED_CHANNELS:
        if MAIN_CHANNEL_ID:
            home_channel = bot.get_channel(MAIN_CHANNEL_ID)
            if home_channel:
                # Redirect Message
                await home_channel.send(
                    f"Oi {message.author.mention}! Get in the Workshop ({home_channel.mention})! I don't listen to chatter in {message.channel.mention}!"
                )
        return

    # ==================================================================
    # 3. GEMINI AI PROCESSING
    # ==================================================================
    logging.info(f"AI Triggered by {message.author} in {message.channel.name}")

    try:
        async with message.channel.typing():

            if message.channel.id not in chat_sessions:
                chat_sessions[message.channel.id] = client.chats.create(
                    model=MODEL_NAME,
                    config=types.GenerateContentConfig(
                        temperature=0.8,
                        system_instruction=get_system_instruction()
                    )
                )

            chat = chat_sessions[message.channel.id]
            clean_text = re.sub(f'<@!?{bot.user.id}>', '', message.content).strip()

            message_parts = []

            # Handle Images
            if message.attachments:
                for attachment in message.attachments:
                    if attachment.content_type and attachment.content_type.startswith('image'):
                        image_bytes = await attachment.read()
                        img = Image.open(io.BytesIO(image_bytes))
                        message_parts.append(img)

            if clean_text:
                # Soft prompt for brevity
                message_parts.append(clean_text + " (Respond in 1-3 sentences max)")
            elif is_slurred:
                 message_parts.append(f"[User muttered a slur: '{message.content}']. React angrily but briefly.")
            elif message_parts:
                message_parts.append("Analyze this image. Be brief.")
            else:
                message_parts.append("[User poked you]. Ask what they want, briefly.")

            try:
                response = chat.send_message(message_parts)
                response_text = response.text

                if len(response_text) > 2000:
                    for i in range(0, len(response_text), 2000):
                        await message.reply(response_text[i:i+2000])
                else:
                    await message.reply(response_text)

            except errors.ClientError as e:
                if "429" in str(e):
                    logging.warning("Quota hit. Pausing...")
                    await asyncio.sleep(10)
                    try:
                        response = chat.send_message(message_parts)
                        await message.reply(response.text)
                    except Exception:
                        await message.reply("*[Overheated]* ...Give me a minute...")
                else:
                    raise e

    except Exception as e:
        logging.error(f"Crash: {e}", exc_info=True)
        await message.reply(f"⚠️ **Error:** {e}")

bot.run(DISCORD_TOKEN)
