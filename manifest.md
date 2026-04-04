# 📜 Project Manifest: DabBot (Rev 26)
**Codename:** "The Visual Artificer"
**Date:** January 3, 2026
**Engine:** Python 3.12+ / Discord.py / Gemini 2.5 Flash

## 📂 File Structure
* `bot.py` - The Core Logic (AI, Dice, API, Embeds).
* `installer.py` - Environment Setup Script (Auto-installs libraries).
* `starter.bat` - The Launcher.
* `persona.txt` - Russ T.'s Personality Instructions.
* `.env` - API Keys and Config Secrets.
* `requirements.txt` - Library Dependencies.
* `journal.txt` - (Auto-created) Stores persistent notes.
* `macros.json` - (Auto-created) Stores user dice shortcuts.

## ✨ New Features in Rev 26
1.  **Visual Polish (Embeds):**
    * `!help`, `!roll`, and `!lookup` now use formatted **Discord Embeds** (colored boxes, cards, and fields) instead of plain text.
2.  **The Compendium (API):**
    * Connects to **Open5e** to fetch official D&D rules.
    * Displays a "Rule Card" followed by Russ T.'s goblin interpretation.
3.  **Data Persistence:**
    * **Journal:** Writes notes to a physical text file so they survive reboots.
    * **Macros:** Saves user weapon shortcuts to a JSON database.
4.  **Global vs. Local:**
    * **Utilities** (Dice/Notes) work in **ANY** channel.
    * **Persona** (Chatting with Russ) only works in **APPROVED** channels.

## 🛠️ Command List

### 🎲 Dice & Math (Global)
* `!roll 1d20` : Standard roll.
* `!roll 2d6 1d4` : Multi-dice summation.
* `!save [name] [dice]` : Save a macro (e.g., `!save sword 2d6`).
* `!roll [name]` : Roll a saved macro (e.g., `!roll sword`).

### 📜 The Logbook (Global)
* `!note [text]` : Appends a timestamped entry to `journal.txt`.
* `!readnotes` : Displays the last 10 lines of the journal.

### 🔎 Intelligence (Global)
* `!lookup [spell/monster]` : Fetches data from Open5e API.
    * *Returns:* An Official Embed Card + A Goblin AI Summary.

### 🤖 System & AI (Global / Restricted)
* `!help` : Displays the Workshop Manual (Embed).
* `!memorywipe` : Clears the bot's short-term AI memory (RAM).
* `@Russ T. [message]` : Chat with the goblin **(Approved Channels Only)**.
* `[Upload Image]` : Russ T. analyzes the photo using his cybernetic eye.

## 🚀 Installation & Usage
1.  **Install:** Run `python installer.py` (or double-click).
2.  **Configure:** Edit `.env` with your Keys and Channel IDs.
3.  **Run:** Double-click `starter.bat`.
