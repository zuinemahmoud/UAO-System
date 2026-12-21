from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from uao.core import AUDIO_EXTENSIONS, UAOError, inspect_wav


@dataclass(frozen=True)
class Track:
    id: str
    path: str
    name: str
    extension: str
    size_bytes: int
    artist: str | None = None
    album: str | None = None
    duration_seconds: float | None = None
    sample_rate: int | None = None
    channels: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def default_data_root() -> Path:
    return Path.home() / "UAO-DATA"


def ensure_data_layout(root: Path | None = None) -> dict[str, Path]:
    """Create UAO data folders only; never copy, move, or scan user files implicitly."""
    base = (root or default_data_root()).expanduser()
    if base.is_symlink():
        raise UAOError("Le dossier de données ne peut pas être un lien symbolique.")
    try:
        base.mkdir(parents=True, exist_ok=True)
        resolved = base.resolve(strict=True)
        if not resolved.is_dir():
            raise UAOError("Le chemin des données UAO n'est pas un dossier.")
        folders = {name: resolved / name for name in
                   ("MUSIC", "OUTPUT", "REFERENCES", "REPORTS", "TEMP")}
        for folder in folders.values():
            if folder.is_symlink():
                raise UAOError(f"Lien symbolique interdit: {folder.name}")
            folder.mkdir(exist_ok=True)
            if not folder.is_dir():
                raise UAOError(f"Chemin de données invalide: {folder.name}")
        return folders
    except OSError as exc:
        raise UAOError(f"Impossible de préparer les dossiers UAO: {exc}") from exc


def _natural_key(value: str):
    return [int(part) if part.isdigit() else part.casefold()
            for part in re.split(r"(\d+)", value)]


def scan_library(root: Path, recursive: bool = True) -> list[Track]:
    """Read-only scan of one explicitly configured music root."""
    root = root.expanduser()
    if root.is_symlink():
        raise UAOError("La bibliothèque ne peut pas être un lien symbolique.")
    try:
        root = root.resolve(strict=True)
    except OSError as exc:
        raise UAOError(f"Bibliothèque introuvable: {root}") from exc
    if not root.is_dir():
        raise UAOError("La bibliothèque sélectionnée n'est pas un dossier.")

    iterator = root.rglob("*") if recursive else root.iterdir()
    tracks: list[Track] = []
    for path in iterator:
        try:
            if path.is_symlink() or not path.is_file() or path.suffix.lower() not in AUDIO_EXTENSIONS:
                continue
            before = path.stat()
            after = path.stat()
            if (before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_ino, after.st_size, after.st_mtime_ns
            ):
                continue
            info = inspect_wav(path) if path.suffix.lower() == ".wav" else {}
            tracks.append(Track(
                id=hashlib.sha256(
                    f"{path}:{after.st_size}:{after.st_mtime_ns}".encode("utf-8")
                ).hexdigest()[:16], path=str(path), name=path.name,
                extension=path.suffix.lower(), size_bytes=after.st_size,
                duration_seconds=info.get("duration_seconds"),
                sample_rate=info.get("sample_rate"), channels=info.get("channels"),
            ))
        except OSError:
            continue
    return sorted(tracks, key=lambda track: _natural_key(track.name))


def search_tracks(tracks: list[Track], query: str = "") -> list[Track]:
    term = query.strip().casefold()
    if not term:
        return list(tracks)
    return [track for track in tracks if term in track.name.casefold()
            or term in track.extension.casefold()]
