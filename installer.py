"""
DabBot Environment Installer
============================
A setup utility for the DabBot project. This script automates the initialization
process by installing dependencies, verifying the environment, and creating
necessary data files (journals, macros). Revision is read from VERSION.

Usage:
    Run this script directly via Python:
    python installer.py

Author: Dack's DND Tools Project
"""

import sys
import subprocess
import os
import json

def get_script_directory():
    """
    Retrieves the absolute path of the folder containing this script.
    This ensures file lookups work correctly regardless of where the
    terminal command was initiated.
    """
    return os.path.dirname(os.path.abspath(__file__))


def load_revision(base_dir: str) -> str:
    version_path = os.path.join(base_dir, "VERSION")
    try:
        with open(version_path, "r", encoding="utf-8") as f:
            rev = f.read().strip()
            if rev:
                return rev
    except OSError:
        pass
    return "41"


def print_header(revision: str):
    """Prints a visual header for the installer."""
    label = f"Revision {revision}"
    print("======================================================")
    print(f"   DABBOT ENVIRONMENT INSTALLER ({label})")
    print("======================================================")
    print("")

def check_file_exists(filepath):
    """
    Helper to check if a file exists and print status.
    Returns True if found, False otherwise.
    """
    filename = os.path.basename(filepath)
    if os.path.exists(filepath):
        print(f" [OK] Found {filename}")
        return True
    else:
        return False

def install_requirements(base_dir):
    """
    Installs Python dependencies listed in requirements.txt.
    """
    print("\n[Step 1/4] Checking dependencies...")
    req_file = os.path.join(base_dir, "requirements.txt")

    if not check_file_exists(req_file):
        print(f"\n[ERROR] requirements.txt not found in: {base_dir}")
        print("Please ensure requirements.txt exists with the following content:")
        print("discord.py\ngoogle-genai\npython-dotenv\nPillow\nrequests")
        return False

    print("\n[Step 2/4] Installing libraries via pip...")
    print("------------------------------------------------------")

    try:
        # upgrade pip first
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])

        # install requirements
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])

        print("------------------------------------------------------")
        print(" [SUCCESS] Libraries installed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print("------------------------------------------------------")
        print(f"\n[ERROR] Installation failed: {e}")
        print("Please check your internet connection or try running as Administrator.")
        return False

def create_default_files(base_dir):
    """
    Creates necessary data files for DabBot if they are missing.
    - journal.txt: For persistent logs.
    - macros.json: For user dice shortcuts.
    """
    print("\n[Step 3/4] Initializing data files...")

    # 1. Setup macros.json
    macros_path = os.path.join(base_dir, "macros.json")
    if not os.path.exists(macros_path):
        try:
            with open(macros_path, 'w') as f:
                json.dump({}, f, indent=4)
            print(" [CREATED] macros.json (Database for dice shortcuts)")
        except Exception as e:
            print(f" [ERROR] Could not create macros.json: {e}")
    else:
        print(" [OK] macros.json found.")

    # 2. Setup journal.txt
    journal_path = os.path.join(base_dir, "journal.txt")
    if not os.path.exists(journal_path):
        try:
            with open(journal_path, 'w', encoding='utf-8') as f:
                f.write("--- RUSS T. LOGBOOK INITIALIZED ---\n")
            print(" [CREATED] journal.txt (Persistent logbook)")
        except Exception as e:
            print(f" [ERROR] Could not create journal.txt: {e}")
    else:
        print(" [OK] journal.txt found.")

def final_verification(base_dir):
    """
    Checks for essential configuration files (.env, persona.txt).
    """
    print("\n[Step 4/4] Verifying configuration...")

    # Check .env
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        print(" [OK] .env file found.")
    else:
        print(" [WARNING] .env file is missing!")
        print("           You must create this file and add DISCORD_TOKEN and GEMINI_API_KEY.")

    # Check persona.txt
    persona_path = os.path.join(base_dir, "persona.txt")
    if os.path.exists(persona_path):
        print(" [OK] persona.txt found.")
    else:
        print(" [WARNING] persona.txt is missing.")
        print("           The bot will use a default personality, but character depth will be limited.")

def main():
    """Main execution flow."""
    # Locate the script's directory
    base_dir = get_script_directory()
    revision = load_revision(base_dir)
    print_header(revision)
    print(f"Working Directory: {base_dir}")

    # Run Installation
    if install_requirements(base_dir):
        # Initialize default data files (journal, macros)
        create_default_files(base_dir)

        # Verify Config
        final_verification(base_dir)

        print("\n======================================================")
        print("       INSTALLATION COMPLETE!")
        print("======================================================")
        print(" You can now run 'starter.bat' to launch DabBot.")
        print("======================================================")
    else:
        print("\n======================================================")
        print("       INSTALLATION FAILED")
        print("======================================================")

    # Pause so user can read output
    print("\n")
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()
