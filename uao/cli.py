from __future__ import annotations

import json
import os
import shlex
import sys
from pathlib import Path

from uao import __version__
from uao.core import (
    CONFIG_DIR, UAOError, find_audio_files, load_state, read_private_json,
    save_state, select_output, select_source, write_private_json,
)
from uao.app import run as run_library_app
from uao.analyzer import analyze_file, detect_tools
from uao.compare import compare_files

PROFILE = CONFIG_DIR / "profile.json"
PROFILE_FIELDS = ("artist", "studio", "country", "rights_holder", "copyright",
                  "metadata_preferences", "processing_preferences")
COMMANDS = {
    "setup": "Configure the private user and studio profile.",
    "select": "Select the original audio folder: select PATH",
    "output": "Select a separate destination folder: output PATH",
    "analyze": "Read-only FFprobe/FFmpeg analysis: analyze [--recursive]",
    "cleaning": "Audio cleaning module (not integrated yet).",
    "master": "Mastering module (not integrated yet).",
    "enhance": "Enhancement module (not integrated yet).",
    "compare": "Read-only comparison: compare REFERENCE_PATH CANDIDATE_PATH",
    "fingerprint": "Acoustic fingerprints (not integrated yet).",
    "watermark": "Watermark tools (not integrated yet).",
    "tags": "Metadata tools (not integrated yet).",
    "full edit": "Run only user-selected modules (not integrated yet).",
    "report": "Processing reports (not integrated yet).",
    "status": "Display system status.",
    "exit": "Close UAO System.",
}


def _validate_profile(data):
    if not isinstance(data, dict):
        raise UAOError("Profil utilisateur invalide.")
    unknown = set(data) - set(PROFILE_FIELDS)
    if unknown:
        raise UAOError("Champ(s) de profil non autorisé(s): " + ", ".join(sorted(unknown)))
    for key, value in data.items():
        if not isinstance(value, str) or len(value) > 500 or "\x00" in value:
            raise UAOError(f"Valeur invalide pour le champ {key}.")
    return data


def paint(value, code):
    if sys.stdout.isatty() and os.environ.get("NO_COLOR") is None:
        return f"\033[{code}m{value}\033[0m"
    return value


def banner():
    print(paint("\n  UAO SYSTEM — UNIVERSAL AUDIO ENGINE\n", "1;36"))


def help_screen(topic=None):
    if topic:
        print(f"{topic}: {COMMANDS[topic]}" if topic in COMMANDS else "Unknown command. Type help.")
        return
    for name, description in COMMANDS.items():
        print(f"  {name:<14} {description}")


def setup():
    print("\nUAO PRIVATE PROFILE")
    fields = {"artist": "Artist / producer", "studio": "Studio / label",
              "country": "Country", "rights_holder": "Rights holder",
              "copyright": "Copyright preference", "metadata_preferences": "Metadata preferences",
              "processing_preferences": "Processing preferences"}
    old = _validate_profile(read_private_json(PROFILE))
    data = {}
    for key, label in fields.items():
        current = old.get(key, "")
        answer = input(f"{label} [{current}]: ").strip()
        data[key] = answer if answer else current
    write_private_json(PROFILE, _validate_profile(data))
    print("Profil enregistré localement.")


def status():
    state = load_state()
    print(f"Version: {__version__}\nSource: {state.get('source', 'not selected')}\nOutput: {state.get('output', 'not selected')}")
    tools = detect_tools()
    print("Music Library: available | Analyze: available | Compare: available | Other modules: planned")
    print("FFprobe: " + ("available" if tools["ffprobe"]["available"] else "missing (reduced analysis)"))
    print("FFmpeg: " + ("available" if tools["ffmpeg"]["available"] else "missing (no LUFS/LRA/true peak)"))


def command_analyze(arguments):
    recursive = "--recursive" in arguments
    if any(arg != "--recursive" for arg in arguments):
        raise UAOError("Option inconnue.")
    state = load_state()
    if not state.get("source"):
        raise UAOError("Choisis d'abord la source: select CHEMIN")
    if not state.get("output"):
        raise UAOError("Choisis d'abord la destination: output CHEMIN")
    source, output = Path(state["source"]), Path(state["output"])
    if not source.is_dir() or not output.is_dir():
        raise UAOError("Source ou destination introuvable.")
    from uao.core import validate_separation
    validate_separation(source.resolve(), output.resolve())
    files = find_audio_files(source.resolve(), recursive=recursive)
    results = []
    for path in files:
        try:
            results.append(analyze_file(path))
        except Exception as exc:
            results.append({"file": path.name, "status": "failed", "error": str(exc)})
    report = {"source": str(source.resolve()), "recursive": recursive,
              "audio_files_found": len(files), "files": results, "read_only": True,
              "capabilities": detect_tools()}
    print(json.dumps(report, ensure_ascii=False, indent=2))


def command_compare(arguments):
    if len(arguments) != 2:
        raise UAOError("Usage: compare REFERENCE_PATH CANDIDATE_PATH")
    result = compare_files(Path(arguments[0]), Path(arguments[1]))
    print(json.dumps(result, ensure_ascii=False, indent=2))


def dispatch(line):
    try:
        parts = shlex.split(line)
    except ValueError as exc:
        print(f"Syntaxe invalide: {exc}")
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
    elif command == "select" and len(arguments) == 1:
        print(f"Source sélectionnée : {select_source(arguments[0])}")
    elif command == "output" and len(arguments) == 1:
        print(f"Destination sélectionnée : {select_output(arguments[0])}")
    elif command == "analyze":
        command_analyze(arguments)
    elif command == "compare":
        command_compare(arguments)
    elif command in ("exit", "quit"):
        return False
    elif command in COMMANDS:
        print(f"[NON INTÉGRÉ] {command} — aucun fichier audio modifié.")
    else:
        print("Commande inconnue. Tape help.")
    return True


def main():
    if len(sys.argv) > 1:
        command = " ".join(sys.argv[1:]).strip()
        if command.lower() in ("--version", "-v"):
            print(f"UAO System {__version__}")
            return 0
        if command.lower() in ("--help", "-h"):
            banner(); help_screen(); return 0
        try:
            dispatch(command)
        except (UAOError, OSError) as exc:
            print(paint(f"[ERROR] {exc}", "1;31")); return 1
        return 0
    return run_library_app()


if __name__ == "__main__":
    raise SystemExit(main())
