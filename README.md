# UAO System
### Universal Audio Engine

UAO System is an independent, international, modular audio application for
artists, producers, studios and labels. MFTH is a technical reference only;
the MFTH project remains separate and untouched.

## First launch
    python -m uao.cli
    python -m uao.cli setup

After installation with `pip install -e .`, use `uao`.

## Working commands
    help
    setup
    select "/path/to/originals"
    output "/path/to/exports"
    analyze
    analyze --recursive
    status
    exit

`select` stores the source folder locally. `output` creates and stores a
separate destination. Source and output cannot be identical or nested. Destination paths are validated before directory creation, so a rejected path cannot create folders inside the originals.

`analyze` inventories supported audio files and calculates SHA-256 hashes.
For WAV files it also reads basic PCM properties. Other formats are inventoried
and hashed, but are not yet decoded technically. UAO checks file metadata before
and after reading; if a file changes during analysis, its hash is rejected.
Analysis is read-only. Recursive scanning is opt-in.

## Not integrated yet
    cleaning, master, enhance, compare, fingerprint,
    watermark, tags, full edit, report

These commands are deliberately inactive. UAO does not claim to master,
clean or modify audio in this version.

## Safety
- Original audio is never overwritten by the current modules.
- Analysis is read-only.
- Source and output folders must be separate.
- Local profile and path state are stored under `~/.config/uao-system`.
- Private configuration files use restrictive permissions and atomic writes.
- Development tests use synthetic audio only.
- Private profiles, keys, audio and production reports stay outside Git.
- Lightweight Python implementation; no external runtime dependencies.
