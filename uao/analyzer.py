from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from uao.core import AUDIO_EXTENSIONS, UAOError, inspect_wav, sha256_file, _file_signature

DEFAULT_TIMEOUT = 180
MAX_CAPTURE = 2 * 1024 * 1024


def detect_tools() -> dict:
    """Report optional audio-tool availability without installing anything."""
    found = {}
    for name in ("ffprobe", "ffmpeg"):
        executable = shutil.which(name)
        found[name] = {"available": bool(executable), "path": executable}
    return found


def _run(command: list[str], timeout: int = DEFAULT_TIMEOUT) -> subprocess.CompletedProcess:
    try:
        result = subprocess.run(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise UAOError(f"Délai dépassé après {timeout} secondes.") from exc
    except OSError as exc:
        raise UAOError(f"Impossible de lancer l'outil audio : {exc}") from exc
    if len(result.stdout) > MAX_CAPTURE or len(result.stderr) > MAX_CAPTURE:
        raise UAOError("Sortie de l'outil audio trop volumineuse; analyse interrompue.")
    return result


def _number(value):
    if value in (None, "", "N/A", "nan", "inf", "-inf"):
        return None
    try:
        number = float(value)
        return number if number == number and abs(number) != float("inf") else None
    except (TypeError, ValueError):
        return None


def _integer(value):
    number = _number(value)
    return int(number) if number is not None and number >= 0 else None


def probe_audio(path: Path, executable: str | None = None, timeout: int = DEFAULT_TIMEOUT) -> dict:
    executable = executable or shutil.which("ffprobe")
    if not executable:
        return {"available": False, "reason": "FFprobe absent"}
    command = [
        executable, "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path),
    ]
    result = _run(command, timeout=timeout)
    if result.returncode != 0:
        message = (result.stderr or "Fichier non décodable par FFprobe.").strip()[-1200:]
        return {"available": True, "error": message}
    try:
        payload = json.loads(result.stdout)
    except (TypeError, ValueError):
        return {"available": True, "error": "Réponse FFprobe JSON invalide."}

    streams = payload.get("streams") or []
    audio = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    if not audio:
        return {"available": True, "error": "Aucun flux audio détecté."}
    fmt = payload.get("format") or {}
    tags = audio.get("tags") or fmt.get("tags") or {}
    return {
        "available": True,
        "container": fmt.get("format_name"),
        "container_long_name": fmt.get("format_long_name"),
        "codec": audio.get("codec_name"),
        "codec_long_name": audio.get("codec_long_name"),
        "duration_seconds": _number(audio.get("duration")) or _number(fmt.get("duration")),
        "sample_rate": _integer(audio.get("sample_rate")),
        "channels": _integer(audio.get("channels")),
        "channel_layout": audio.get("channel_layout"),
        "sample_format": audio.get("sample_fmt"),
        "bits_per_sample": _integer(audio.get("bits_per_sample")) or _integer(audio.get("bits_per_raw_sample")),
        "bit_rate_bps": _integer(audio.get("bit_rate")) or _integer(fmt.get("bit_rate")),
        "tags_present": bool(tags),
    }


def measure_loudness(path: Path, executable: str | None = None, timeout: int = DEFAULT_TIMEOUT) -> dict:
    executable = executable or shutil.which("ffmpeg")
    if not executable:
        return {"available": False, "reason": "FFmpeg absent"}
    command = [
        executable, "-hide_banner", "-nostats", "-v", "info", "-i", str(path),
        "-map", "0:a:0", "-af",
        "loudnorm=I=-24:TP=-2:LRA=7:print_format=json",
        "-f", "null", "-",
    ]
    result = _run(command, timeout=timeout)
    # loudnorm writes its measurement JSON to stderr; it does not write an audio file.
    matches = re.findall(r"\{\s*\"input_i\".*?\}", result.stderr, flags=re.DOTALL)
    if result.returncode != 0:
        return {"available": True, "error": (result.stderr or "Échec de mesure FFmpeg.").strip()[-1200:]}
    if not matches:
        return {"available": True, "error": "Mesures EBU R128 absentes de la réponse FFmpeg."}
    try:
        data = json.loads(matches[-1])
    except ValueError:
        return {"available": True, "error": "Mesures EBU R128 illisibles."}
    return {
        "available": True,
        "integrated_lufs": _number(data.get("input_i")),
        "lra_lu": _number(data.get("input_lra")),
        "true_peak_dbtp": _number(data.get("input_tp")),
        "threshold_lufs": _number(data.get("input_thresh")),
        "target_offset_lu": _number(data.get("target_offset")),
        "method": "FFmpeg loudnorm measurement; no output rendered",
    }


def analyze_file(path: Path, *, ffprobe: str | None = None,
                 ffmpeg: str | None = None, timeout: int = DEFAULT_TIMEOUT) -> dict:
    """Read-only, per-file analysis. Missing tools reduce detail, never block hashing."""
    path = Path(path).expanduser()
    if path.is_symlink() or not path.is_file():
        raise UAOError("Source absente, invalide ou lien symbolique.")
    if path.suffix.lower() not in AUDIO_EXTENSIONS:
        raise UAOError("Format non pris en charge par la bibliothèque UAO.")

    before = path.stat()
    digest = sha256_file(path)
    probe_exe = ffprobe if ffprobe is not None else shutil.which("ffprobe")
    ffmpeg_exe = ffmpeg if ffmpeg is not None else shutil.which("ffmpeg")
    metadata = probe_audio(path, probe_exe, timeout=timeout) if probe_exe else {"available": False, "reason": "FFprobe absent"}
    if metadata.get("available") and not metadata.get("error"):
        technical = "ffprobe"
    else:
        technical = "wav_fallback" if path.suffix.lower() == ".wav" else "hash_only"
        if path.suffix.lower() == ".wav":
            wav = inspect_wav(path)
            if wav.get("wav_readable"):
                metadata = {
                    "available": True, "container": "wav", "codec": wav.get("compression_type"),
                    "duration_seconds": wav.get("duration_seconds"),
                    "sample_rate": wav.get("sample_rate"), "channels": wav.get("channels"),
                    "bits_per_sample": wav.get("sample_width_bytes", 0) * 8,
                    "bit_rate_bps": int(wav.get("bit_rate_kbps", 0) * 1000),
                }
                technical = "wav_fallback"
            else:
                metadata = {"available": False, "error": "WAV illisible et FFprobe indisponible."}

    loudness = measure_loudness(path, ffmpeg_exe, timeout=timeout) if ffmpeg_exe else {
        "available": False, "reason": "FFmpeg absent"
    }
    after = path.stat()
    if path.is_symlink() or _file_signature(before) != _file_signature(after):
        raise UAOError("Le fichier source a changé pendant l'analyse; résultat invalidé.")

    warnings = []
    if not metadata.get("available") or metadata.get("error"):
        warnings.append(metadata.get("error") or metadata.get("reason") or "Métadonnées incomplètes.")
    if not loudness.get("available") or loudness.get("error"):
        warnings.append(loudness.get("error") or loudness.get("reason") or "Mesures de loudness indisponibles.")
    return {
        "file": path.name,
        "extension": path.suffix.lower(),
        "size_bytes": after.st_size,
        "sha256": digest,
        "technical_analysis": technical,
        "metadata": metadata,
        "loudness": loudness,
        "status": "warning" if warnings else "success",
        "warnings": warnings,
        "read_only": True,
    }
