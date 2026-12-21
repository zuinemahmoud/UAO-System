from __future__ import annotations
import json
import os
import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "uao-system"
PROFILE = CONFIG_DIR / "profile.json"

COMMANDS = {
    "setup": "Configure the user and studio profile.",
    "select": "Choose original audio files or source folder.",
    "output": "Choose a separate destination folder.",
    "analyze": "Read-only technical audio analysis.",
    "cleaning": "Optional audio cleaning.",
    "master": "Mastering module.",
    "enhance": "Optional audio enhancement.",
    "compare": "Read-only original/output comparison.",
    "fingerprint": "Generate acoustic fingerprints.",
    "watermark": "Insert or verify watermark.",
    "tags": "Manage audio metadata.",
    "full edit": "Run only the modules selected by the user.",
    "report": "Display processing reports.",
    "status": "Display system status.",
    "exit": "Close UAO System.",
}

def paint(value, code):
    if sys.stdout.isatty() and os.environ.get("NO_COLOR") is None:
        return f"\033[{code}m{value}\033[0m"
    return value

def banner():
    print(paint(r"""
 __  __  ___   ___
 \ \/ / / _ | / _ \
  \  / / __ |/ , _/
  /_/ /_/ |_/_/|_|

       UAO SYSTEM
  UNIVERSAL AUDIO ENGINE
""", "1;36"))

def help_screen(topic=None):
    if topic:
        if topic in COMMANDS:
            print(f"  {topic}: {COMMANDS[topic]}")
        else:
            print("Unknown command. Type help.")
        return
    print(paint("\n  QUICK COMMANDS\n", "1;36"))
    for name, description in COMMANDS.items():
        print(f"  {paint(name, '1;32'):<27} {description}")
    print()

def setup():
    print(paint("\n  UAO SETUP — USER PROFILE\n", "1;36"))
    print("Leave a field empty if it does not apply.")
    fields = {
        "artist": "Artist / producer",
        "studio": "Studio / label",
        "country": "Country",
        "rights_holder": "Rights holder",
        "copyright": "Copyright preference",
    }
    data = {}
    old = {}
    if PROFILE.is_file():
        try:
            old = json.loads(PROFILE.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            old = {}
    for key, label in fields.items():
        current = old.get(key, "")
        answer = input(f"{label} [{current}]: ").strip()
        data[key] = answer if answer else current
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_DIR.chmod(0o700)
    PROFILE.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    PROFILE.chmod(0o600)
    print(paint("\n  [OK] Local profile saved.\n", "1;32"))

def status():
    print(paint("\n  SYSTEM STATUS\n", "1;36"))
    print(f"  Version: 0.1.0")
    print(f"  Profile: {'configured' if PROFILE.is_file() else 'not configured'}")
    print("  Audio modules: not integrated yet")
    print("  Original audio: untouched")

def dispatch(command):
    if command == "help":
        help_screen()
    elif command.startswith("help "):
        help_screen(command[5:].strip())
    elif command == "setup":
        setup()
    elif command == "status":
        status()
    elif command in ("exit", "quit"):
        return False
    elif command in COMMANDS:
        print(paint(f"\n  [PLANNED] {command}", "1;33"))
        print("  This module is not integrated in this initial version.")
        print("  No audio file has been modified.\n")
    elif command:
        print("Unknown command. Type help.")
    return True

def main():
    if len(sys.argv) > 1:
        command = " ".join(sys.argv[1:]).strip().lower()
        if command in ("--version", "-V"):
            print("UAO System 0.1.0")
            return 0
        if command in ("--help", "-h"):
            banner()
            help_screen()
            return 0
        dispatch(command)
        return 0

    banner()
    print("  Type help to see available commands.")
    while True:
        try:
            command = input(paint("UAO > ", "1;32")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not dispatch(command):
            print("Goodbye.")
            break
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
