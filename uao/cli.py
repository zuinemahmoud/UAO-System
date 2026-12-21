from __future__ import annotations

import json
import os
import shlex
import sys
from pathlib import Path

from uao import __version__
from uao.core import (
    CONFIG_DIR, STATE_FILE, UAOError, analyze_source, load_state,
    read_private_json, save_state, select_output, select_source,
    write_private_json,
)

PROFILE = CONFIG_DIR / "profile.json"


PROFILE_FIELDS = (
    "artist", "studio", "country", "rights_holder", "copyright",
    "metadata_preferences", "processing_preferences",
)


def _validate_profile(data):
    if not isinstance(data, dict):
        raise UAOError("Profil utilisateur invalide.")
    unknown = set(data) - set(PROFILE_FIELDS)
    if unknown:
        raise UAOError("Champ(s) de profil non autorisé(s): " + ", ".join(sorted(unknown)))
    for key, value in data.items():
        if not isinstance(value, str):
            raise UAOError(f"Le champ {key} doit être du texte.")
        if len(value) > 500:
            raise UAOError(f"Le champ {key} dépasse 500 caractères.")
        if "\\x00" in value:
            raise UAOError(f"Caractère interdit dans le champ {key}.")
    return data

COMMANDS = {
    "setup": "Configure the private user and studio profile.",
    "select": "Select the original audio folder: select PATH",
    "output": "Select a separate destination folder: output PATH",
    "analyze": "Read-only audio inventory and SHA-256: analyze [--recursive]",
    "cleaning": "Optional audio cleaning (not integrated yet).",
    "master": "Mastering module (not integrated yet).",
    "enhance": "Optional enhancement (not integrated yet).",
    "compare": "Read-only comparison (not integrated yet).",
    "fingerprint": "Acoustic fingerprints (not integrated yet).",
    "watermark": "Watermark tools (not integrated yet).",
    "tags": "Metadata tools (not integrated yet).",
    "full edit": "Run only user-selected modules (not integrated yet).",
    "report": "Processing reports (not integrated yet).",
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
        print(f"  {topic}: {COMMANDS[topic]}" if topic in COMMANDS
              else "Unknown command. Type help.")
        return
    print(paint("\n  QUICK COMMANDS\n", "1;36"))
    for name, description in COMMANDS.items():
        print(f"  {paint(name, '1;32')}  {description}")
    print()


def setup():
    print(paint("\n  UAO SETUP — PRIVATE USER PROFILE\n", "1;36"))
    fields = {
        "artist": "Artist / producer",
        "studio": "Studio / label",
        "country": "Country",
        "rights_holder": "Rights holder",
        "copyright": "Copyright preference",
        "metadata_preferences": "Metadata preferences",
        "processing_preferences": "Processing preferences",
    }
    old = _validate_profile(read_private_json(PROFILE))
    data = {}
    for key, label in fields.items():
        current = old.get(key, "")
        answer = input(f"{label} [{current}]: ").strip()
        data[key] = answer if answer else current
    write_private_json(PROFILE, _validate_profile(data))
    print(paint("  [OK] Profile saved privately on this device.\n", "1;32"))


def status():
    state = load_state()
    print(paint("\n  SYSTEM STATUS\n", "1;36"))
    print(f"  Version: {__version__}")
    print(f"  Profile: {'configured' if PROFILE.is_file() else 'not configured'}")
    print(f"  Source: {state.get('source', 'not selected')}")
    print(f"  Output: {state.get('output', 'not selected')}")
    print("  Working modules: select, output, analyze")
    print("  Mastering / cleaning: not integrated")
    print("  Original audio: read-only")


def command_select(argument):
    value = argument or input("Source folder: ").strip()
    if not value:
        print("No folder selected.")
        return
    path = select_source(value)
    print(paint(f"  [OK] Source selected: {path}", "1;32"))


def command_output(argument):
    value = argument or input("Output folder: ").strip()
    if not value:
        print("No destination selected.")
        return
    path = select_output(value)
    print(paint(f"  [OK] Separate destination selected: {path}", "1;32"))


def command_analyze(arguments):
    recursive = "--recursive" in arguments
    unknown = [arg for arg in arguments if arg != "--recursive"]
    if unknown:
        raise UAOError("Option inconnue: " + " ".join(unknown))

    state = load_state()
    if not state.get("source"):
        raise UAOError("Choisis d'abord la source: select CHEMIN")
    if not state.get("output"):
        raise UAOError("Choisis d'abord la destination: output CHEMIN")

    source = Path(state["source"])
    output = Path(state["output"])
    if not source.is_dir() or not output.is_dir():
        raise UAOError("Source ou destination introuvable. Reconfigure-les.")
    from uao.core import validate_separation
    validate_separation(source.resolve(), output.resolve())

    report = analyze_source(source.resolve(), recursive=recursive)
    print(paint("\n  READ-ONLY AUDIO ANALYSIS\n", "1;36"))
    print(f"  Source: {report['source']}")
    print(f"  Files found: {report['audio_files_found']}")
    print(f"  Recursive scan: {'yes' if recursive else 'no'}")
    for item in report["files"]:
        if "error" in item:
            print(f"  [ERROR] {item['file']}: {item['error']}")
            continue
        print(f"\n  {item['file']}")
        print(f"    Size: {item['size_bytes']} bytes")
        print(f"    SHA-256: {item['sha256']}")
        if "wav" in item:
            wav = item["wav"]
            if wav.get("wav_readable") is False:
                print("    WAV: unreadable or invalid")
            else:
                print(
                    f"    WAV: {wav['channels']} ch | "
                    f"{wav['sample_rate']} Hz | "
                    f"{wav['sample_width_bytes'] * 8}-bit | "
                    f"{wav['duration_seconds']} s | "
                    f"{wav['compression_name']}"
                )
                print(f"    Bitrate PCM théorique: {wav['bit_rate_kbps']} kb/s")
        elif item.get("technical_analysis") == "hash_only":
            print("    Décodage technique: non disponible pour ce format actuellement")
    print(paint("\n  [OK] Analysis finished. No audio was modified.\n", "1;32"))


def dispatch(line):
    try:
        parts = shlex.split(line)
    except ValueError as exc:
        print(f"Invalid command syntax: {exc}")
        return True
    if not parts:
        return True

    command, arguments = parts[0].lower(), parts[1:]
    if command == "help":
        help_screen(" ".join(arguments) if arguments else None)
    elif command == "setup" and not arguments:
        setup()
    elif command == "status" and not arguments:
        status()
    elif command == "select" and len(arguments) <= 1:
        command_select(arguments[0] if arguments else "")
    elif command == "output" and len(arguments) <= 1:
        command_output(arguments[0] if arguments else "")
    elif command == "analyze":
        command_analyze(arguments)
    elif command in ("exit", "quit"):
        return False
    elif command in COMMANDS:
        print(paint(f"\n  [NOT INTEGRATED] {command}", "1;33"))
        print("  This module is not active in this version.")
        print("  No audio file has been modified.\n")
    else:
        print("Unknown command or invalid arguments. Type help.")
    return True


def main():
    if len(sys.argv) > 1:
        command = " ".join(sys.argv[1:]).strip()
        if command.lower() in ("--version", "-v"):
            print(f"UAO System {__version__}")
            return 0
        if command.lower() in ("--help", "-h"):
            banner()
            help_screen()
            return 0
        try:
            dispatch(command)
        except (UAOError, OSError) as exc:
            print(paint(f"[ERROR] {exc}", "1;31"))
            return 1
        return 0

    banner()
    print("  Type help to see available commands.")
    while True:
        try:
            line = input(paint("UAO > ", "1;32"))
            if not dispatch(line):
                print("Goodbye.")
                break
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        except (UAOError, OSError) as exc:
            print(paint(f"[ERROR] {exc}", "1;31"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
