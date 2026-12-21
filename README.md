# UAO System
### Universal Audio Engine

UAO System is a local-first, modular audio application for artists, producers, studios and labels. Its primary experience is selection-based: open the music library, select a track, choose an action and let the selected module do the work.

MFTH is a separate technical reference. UAO does not impose MFTH identity, legal metadata, credentials or DSP settings.

## Target workflow

1. Start UAO and open the configured Music Library.
2. Search or browse tracks in `~/UAO-DATA/MUSIC/`.
3. Select one or more tracks.
4. Choose Analyze, Clean, Master, Enhance, Compare, Metadata, Fingerprint, Watermark or Export.
5. Review and confirm the operation.
6. UAO processes into a separate output location, verifies the result and records a private report.

Default data folders are outside Git: `~/UAO-DATA/MUSIC/`, `OUTPUT/`, `REFERENCES/`, `REPORTS/`, `TEMP/`.

**Important:** the current code does not yet implement the full library-first workflow. These folders and menus are the approved product design, not a claim of current functionality.

## Current working foundation

- Python 3.10+ package and CLI entry point.
- Basic banner/help and command interface.
- Private local profile/configuration under `~/.config/uao-system/`.
- Source/output folder selection and separation checks.
- Read-only FFprobe metadata adapter for supported audio formats.
- Read-only Compare module for exactly two selected files; reports candidate-minus-reference deltas and never renders or changes audio.
- FFmpeg EBU R128 measurement: integrated LUFS, LRA and true peak when installed.
- WAV standard-library fallback when FFprobe is absent.
- SHA-256/source-change checks and private per-track JSON reports (0600).

Advanced foundation commands:

```text
python -m uao.cli
python -m uao.cli setup
help
select "/path/to/originals"
output "/path/to/exports"
analyze
analyze --recursive
status
exit
```

Format-aware metadata and loudness analysis use optional FFprobe/FFmpeg adapters. Without FFprobe, WAV falls back to the standard library and other formats are hash-only. Without FFmpeg, loudness values are omitted. Real-device Termux integration remains to be validated. Compare is now available as a read-only two-file comparison (technical properties, EBU R128 measurements and SHA-256 identity). Cleaning, Mastering, Enhance, Metadata, Fingerprint, Watermark and Export are not implemented.

## Safety

- Original audio is never overwritten.
- Source and output folders cannot be identical or nested.
- Analysis is read-only.
- Profiles and path state remain private and local.
- Audio, keys, tokens, fingerprints and private reports are not committed.
- Development tests use synthetic audio only.
- Each track must fail independently without blocking the rest of a batch.

## Documentation

- `CAHIER_DES_CHARGES.md` — product requirements and MFTH migration policy.
- `ARCHITECTURE.md` — layers, module contracts, user flow and job lifecycle.
- `PLAN_DE_TEST.md` — verification checklist and release gate.
- `CHANGELOG.md` — verified decision and implementation history.

## Current status

The library, keyboard-driven selection flow, orchestrator and first Analyze engine are implemented. This is not yet a graphical/no-typing interface. Processing modules remain unavailable and the full product is not complete.
