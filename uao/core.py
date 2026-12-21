from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
import wave
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "uao-system"
STATE_FILE = CONFIG_DIR / "state.json"
AUDIO_EXTENSIONS = {
    ".wav", ".flac", ".mp3", ".m4a", ".aiff", ".aif", ".ogg", ".opus"
}


class UAOError(Exception):
    """Expected, user-facing UAO error."""


def ensure_private_config() -> None:
    if CONFIG_DIR.is_symlink():
        raise UAOError("Le dossier de configuration est un lien symbolique.")
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_DIR.is_dir():
        raise UAOError("Le dossier de configuration est invalide.")
    os.chmod(CONFIG_DIR, 0o700)


def read_private_json(path: Path, default: dict | None = None) -> dict:
    ensure_private_config()
    if path.is_symlink():
        raise UAOError(f"Fichier de configuration symbolique refusé: {path.name}")
    if not path.exists():
        return default or {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise UAOError(f"Configuration illisible ({path.name}): {exc}") from exc
    if not isinstance(data, dict):
        raise UAOError(f"Format de configuration invalide: {path.name}")
    return data


def write_private_json(path: Path, data: dict) -> None:
    ensure_private_config()
    if path.is_symlink():
        raise UAOError(f"Écriture refusée sur un lien symbolique: {path.name}")

    fd, temporary = tempfile.mkstemp(prefix=".uao-", dir=str(CONFIG_DIR))
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def load_state() -> dict:
    return read_private_json(STATE_FILE)


def save_state(state: dict) -> None:
    write_private_json(STATE_FILE, state)


def resolve_existing_directory(value: str) -> Path:
    raw = Path(value).expanduser()
    if raw.is_symlink():
        raise UAOError("Les liens symboliques ne sont pas acceptés comme dossiers.")
    try:
        path = raw.resolve(strict=True)
    except OSError as exc:
        raise UAOError(f"Dossier introuvable: {value}") from exc
    if not path.is_dir():
        raise UAOError(f"Ce chemin n'est pas un dossier: {value}")
    return path


def resolve_output_directory(value: str) -> Path:
    """Resolve and validate a destination without creating it."""
    raw = Path(value).expanduser()
    if raw.is_symlink():
        raise UAOError("La destination ne peut pas être un lien symbolique.")
    try:
        path = raw.resolve(strict=False)
    except OSError as exc:
        raise UAOError(f"Destination invalide: {exc}") from exc
    if path.exists() and not path.is_dir():
        raise UAOError("La destination existe mais n'est pas un dossier.")
    return path


def validate_separation(source: Path, output: Path) -> None:
    if source == output or source in output.parents or output in source.parents:
        raise UAOError(
            "Source et destination doivent être séparées, sans imbrication."
        )


def select_source(value: str) -> Path:
    source = resolve_existing_directory(value)
    state = load_state()
    output_value = state.get("output")
    if output_value:
        validate_separation(source, Path(output_value))
    state["source"] = str(source)
    save_state(state)
    return source


def select_output(value: str) -> Path:
    state = load_state()
    source_value = state.get("source")
    if not source_value:
        raise UAOError("Choisis d'abord un dossier source avec: select CHEMIN")
    source = resolve_existing_directory(source_value)
    output = resolve_output_directory(value)
    # Crucial: reject nested paths before creating anything on disk.
    validate_separation(source, output)
    try:
        output.mkdir(parents=True, exist_ok=True)
        output = output.resolve(strict=True)
    except OSError as exc:
        raise UAOError(f"Impossible de créer la destination: {exc}") from exc
    validate_separation(source, output)
    state["output"] = str(output)
    save_state(state)
    return output


def find_audio_files(source: Path, recursive: bool = False) -> list[Path]:
    iterator = source.rglob("*") if recursive else source.iterdir()
    files = []
    for item in iterator:
        try:
            if item.is_symlink() or not item.is_file():
                continue
            if item.suffix.lower() in AUDIO_EXTENSIONS:
                files.append(item)
        except OSError:
            continue
    return sorted(files, key=lambda p: str(p).lower())


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_wav(path: Path) -> dict:
    """Read basic WAV/PCM properties without modifying the source."""
    try:
        with wave.open(str(path), "rb") as audio:
            frames = audio.getnframes()
            rate = audio.getframerate()
            channels = audio.getnchannels()
            width = audio.getsampwidth()
            return {
                "wav_readable": True,
                "channels": channels,
                "sample_rate": rate,
                "sample_width_bytes": width,
                "frames": frames,
                "duration_seconds": round(frames / rate, 3) if rate else None,
                "compression_type": audio.getcomptype(),
                "compression_name": audio.getcompname(),
                "bit_rate_kbps": round(rate * channels * width * 8 / 1000, 1),
            }
    except (wave.Error, EOFError, OSError):
        return {"wav_readable": False}


def _file_signature(info) -> tuple:
    """Metadata used to detect changes during a read-only analysis."""
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def analyze_source(source: Path, recursive: bool = False) -> dict:
    files = find_audio_files(source, recursive=recursive)
    results = []

    for path in files:
        relative = str(path.relative_to(source))
        try:
            if path.is_symlink():
                results.append({
                    "file": relative,
                    "error": "Lien symbolique détecté; fichier ignoré.",
                })
                continue

            before = path.stat()
            digest = sha256_file(path)

            wav_info = None
            if path.suffix.lower() == ".wav":
                wav_info = inspect_wav(path)

            after = path.stat()
            if path.is_symlink() or _file_signature(before) != _file_signature(after):
                results.append({
                    "file": relative,
                    "error": (
                        "Fichier modifié pendant l'analyse; "
                        "empreinte SHA-256 non validée."
                    ),
                })
                continue

            item = {
                "file": relative,
                "extension": path.suffix.lower(),
                "size_bytes": after.st_size,
                "sha256": digest,
                "technical_analysis": (
                    "available" if wav_info and wav_info.get("wav_readable")
                    else "unreadable" if wav_info
                    else "hash_only"
                ),
            }

            if wav_info is not None:
                item["wav"] = wav_info

            results.append(item)

        except OSError as exc:
            results.append({
                "file": relative,
                "error": f"Lecture impossible: {exc}",
            })

    return {
        "source": str(source),
        "recursive": recursive,
        "audio_files_found": len(files),
        "files": results,
        "read_only": True,
    }
