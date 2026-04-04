import sys
import subprocess
import os

def get_script_directory():
    """Finds the folder where this script is actually located."""
    return os.path.dirname(os.path.abspath(__file__))

def main():
    print("======================================================")
    print("       DABBOT ENVIRONMENT INSTALLER (Python)          ")
    print("======================================================")
    
    # 1. SET THE PATH
    # This forces Python to look in the folder containing installer.py
    base_dir = get_script_directory()
    req_file = os.path.join(base_dir, "requirements.txt")
    
    print(f"\n[Info] Searching in: {base_dir}")

    # 2. CHECK FOR REQUIREMENTS
    if not os.path.exists(req_file):
        print("\n[ERROR] requirements.txt not found!")
        print(f"Looking for: {req_file}")
        print("Make sure installer.py and requirements.txt are in the same folder.")
        input("Press Enter to exit...")
        sys.exit(1)
    else:
        print(" [OK] Found requirements.txt")

    # 3. INSTALL
    print("\n[Action] Installing libraries via pip...")
    print("------------------------------------------------------")
    
    try:
        # We pass the full path (req_file) to pip so it can't miss it
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
        
        print("------------------------------------------------------")
        print("\n [SUCCESS] Libraries installed successfully.")
        
    except subprocess.CalledProcessError:
        print("------------------------------------------------------")
        print("\n [ERROR] Installation failed.")
        print(" Please check your internet connection.")
        input("Press Enter to exit...")
        sys.exit(1)

    # 4. FINAL CHECKS
    print("\n[Action] Verifying project files...")
    
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        print(" [OK] .env file found.")
    else:
        print(" [WARNING] .env file is missing! (You need this for API Keys)")

    persona_path = os.path.join(base_dir, "persona.txt")
    if os.path.exists(persona_path):
        print(" [OK] persona.txt found.")
    else:
        print(" [WARNING] persona.txt is missing.")

    print("\n======================================================")
    print("       INSTALLATION COMPLETE!")
    print("       You can now run 'starter.bat'")
    print("======================================================")
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()