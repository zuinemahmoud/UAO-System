# UAO SYSTEM — PRODUCT REQUIREMENTS & CONSOLIDATED SPECIFICATION

**Product:** UAO System — Universal Audio Engine
**Status:** Product design consolidated; implementation in progress.
**Source of truth:** this repository, branch `main`.
**MFTH relationship:** MFTH is a separate project and technical reference. Its identity, credentials, private data and production files are never imposed on UAO.

## 1. Product vision

UAO is a local-first, modular audio application for artists, producers, studios and labels. Its normal use must be selection-based, not command-based:

1. Start UAO.
2. Open the Music Library.
3. Search or browse tracks.
4. Select one track or a batch.
5. Choose an action from the contextual menu.
6. Review the operation and confirm.
7. UAO executes, verifies, reports and preserves the original.

Typing commands remains an advanced/automation interface. It is not the primary user experience.

**Core rule: select, choose, confirm, execute.** Routine work must not require command syntax.

## 2. Product principles

- Local-first processing; no automatic upload or cloud processing.
- One application, one orchestrator, independent modules.
- Original audio is never overwritten, moved, renamed or deleted by processing.
- No DSP or optional operation is silently applied.
- Missing measurements remain unknown; never guess technical values.
- One failed track must not stop unrelated tracks in a batch.
- Every job is traceable through private local history.
- UAO must not impose MFTH identity or legal metadata.
- Termux and modest Android devices are first-class targets.
- Planned features must never be described as implemented before code and tests prove them.

## 3. Startup, library and selection workflow

### 3.1 Default startup

The default launch opens the **Music Library**, not a command prompt. Main navigation:

1. Music Library
2. Recent tracks / projects
3. Batch operations
4. Presets and preferences
5. Reports and history
6. Module status / dependencies
7. Help
8. Exit

First launch creates the data folders and guides the user to accept the default music folder or register another folder. It never moves or copies existing audio automatically.

### 3.2 Data folders

Default data root: `~/UAO-DATA/`, strictly outside the Git repository.

- `MUSIC/` — dedicated music library scanned by default.
- `OUTPUT/` — generated files grouped by module/project.
- `REFERENCES/` — optional reference tracks, read-only.
- `REPORTS/` — private job reports.
- `TEMP/` — isolated temporary workspaces.

Private configuration stays under `~/.config/uao-system/` (profile, preferences, library roots and state). These are defaults, not hard-coded restrictions. The user may register existing folders as additional roots. UAO must not scan the whole phone by default. Android shared-storage access is optional and explained if permission is missing.

### 3.3 Search and selection

Search by filename/title, artist, album, format and available metadata. Scan recursively only within configured roots. Support natural sorting, pagination and large libraries without loading audio into memory. Show available information: title/file name, artist/album, format, duration, sample rate and channels. Distinguish missing metadata from unknown technical data. Support one track, multiple tracks, filtered results or an album/folder selection. Duplicate detection may warn using size/hash but must never delete or merge automatically.

### 3.4 Contextual action menu

After selection, show applicable actions:

- Analyze
- Clean
- Master
- Enhance
- Compare versions
- Edit metadata / artwork
- Fingerprint / identify
- Add or verify watermark
- Export / convert
- View history / report

Unavailable modules remain visible but disabled with the missing dependency/prerequisite explained. Every write-producing action shows a plan, parameters and destination before confirmation. No destructive or overwrite-style action is offered.

### 3.5 Progress and results

Show selected tracks, module, current stage, genuine progress, warnings, skipped operations, output destination, verification and before/after measurements where relevant. Do not invent percentages. Per-track failures are isolated and included in the batch summary.

## 4. Architecture

### 4.1 Layers

1. Presentation: interactive CLI menus, keyboard navigation, search, progress and reports.
2. Application orchestrator: resolve selections, validate requests, schedule modules and isolate failures.
3. Library service: indexing, search, metadata cache and source identity.
4. Module layer: Analyze, Cleaning, Master, Enhance, Compare, Metadata/Artwork, Fingerprint, Watermark and Export.
5. Audio adapters: FFmpeg/FFprobe and optional specialist tools, detected at runtime.
6. Safety/storage: path validation, hashes, collision protection, atomic writes, locks and recovery.
7. History/report: private operation records and reproducible settings.

Modules communicate through documented request/result models. They must not import each other's private implementation or silently chain into another module.

### 4.2 Standard module contract

Every module declares its name/version, supported formats, dependencies, read/write behavior, input validation, parameters/defaults, output rules, verification criteria, warnings/failure codes and tests. Tests use synthetic audio only.

### 4.3 Job lifecycle

Resolve selected files -> capture source identity -> validate dependencies/paths/space -> show plan -> obtain confirmation -> execute in isolated workspace -> verify output and source identity -> atomically finalize collision-free output -> write private history/report -> clean temporary files.

If the source changes during processing, invalidate that track. Never write to the source path or overwrite an existing output.

## 5. Module requirements

### 5.1 Music Library

Discovery/search/selection only; no audio processing. Configured roots, incremental index, natural sort, pagination, multi-selection, duplicate warnings and safe index rebuild. Acceptance: fresh launch finds tracks in the configured MUSIC folder and presents selectable results without requiring a command.

### 5.2 Analyze

Read-only. Report container/codec, duration, sample rate, channel count/layout, bit depth/sample format when exposed, bitrate where meaningful, integrated LUFS, LRA, true peak, decode errors and supported diagnostics. FFprobe is the primary metadata adapter; FFmpeg EBU R128 is used for loudness when available. Never guess unavailable values. Targets: WAV, FLAC, MP3, M4A/AAC, AIFF/AIF, OGG/Vorbis and Opus, subject to runtime decoder support.

### 5.3 Cleaning

Separate from Enhance and Master. Analyze first, show detected issues and proposed corrections, let the user select each operation, and never apply unselected DSP. Potential independently implemented operations: click/pop removal, DC offset correction, silence trim, channel repair, noise reduction and de-clicking. Always render to a new output and verify it.

### 5.4 Mastering

Independent configurable module. Explicit target profile, separate measurement/render stages, visible DSP chain and parameters, final LUFS/true-peak verification, collision-safe output. No silent EQ, multiband compression, saturation, exciter, stereo widening or limiting. Album consistency analysis is optional. MFTH chains are named opt-in presets only after audit and approval.

### 5.5 Enhance

Separate creative/technical module, not a synonym for Cleaning or Mastering. Every effect is optional, explained and independently testable. No silent DSP.

### 5.6 Compare

Read-only comparison of exactly two selected files, in reference-then-candidate order. The current implementation compares available duration, sample rate, channels, bit depth, bitrate, integrated LUFS, LRA, true peak, container, codec, channel layout and sample format; it also reports SHA-256 identity. Numeric deltas are candidate minus reference. Missing values remain null and generate warnings. No waveform/spectral analysis, A/B playback or subjective quality score is claimed.

### 5.7 Metadata and artwork

Display existing tags first. User chooses fields to edit. Preserve unrelated tags by default. Artwork matches are suggestions and require confirmation. Never invent artist, label, publisher, copyright, release date or rights. Write a new copy, read back tags/artwork and verify.

### 5.8 Fingerprint and identification

Chromaprint/fpcalc adapter when installed. Fingerprints and service responses are private by default. Online identification is optional and requires consent. Lookup failure must not alter audio or block other modules.

### 5.9 Watermark

Optional watermarking and verification via a supported tool such as audiowmark. Keys remain local/private and are never created or replaced without explicit authorization. Verification must not be inferred from process exit code alone. A watermark is not legal proof or copyright registration.

### 5.10 Export and conversion

Explicit format, bit depth, sample rate, channel and bitrate choices. Explain lossy conversion and upsampling limitations. Verify output properties; never imply that conversion restores information lost in a lossy source.

### 5.11 Reports and history

Private records include timestamp, module/version, source hash/properties, selected settings, tool versions, outputs/hashes, verification, warnings and errors. Reports stay local by default. Public-safe diagnostics require explicit review and exclude personal paths, audio, keys, fingerprints and profile fields.

## 6. MFTH Audio Engine — consolidated migration reference

MFTH remains separate. The public MFTH README and historical V7.6/V10 source were inspected for this design; code is not copied wholesale.

### 6.1 Reusable engineering patterns

- local-first automation and immutable originals;
- per-track failure isolation and processing records;
- FFprobe technical inspection;
- FFmpeg EBU R128 loudness/true-peak measurement;
- iterative loudness correction with final measurement;
- FLAC 24-bit/48 kHz master and optional streaming deliverables (e.g. -14 LUFS) / MP3 320 kbps;
- SHA-256 source identity and collision-free names;
- Chromaprint fingerprints;
- watermark add-and-verify;
- metadata write/read-back verification and artwork matching;
- unique IDs, registries and album-level consistency checks;
- explicit dependency checks and temporary workspaces.

### 6.2 MFTH-specific behavior that must not become universal

Artist/studio identity (Mahmoud Zuine, MFTH Studio, Made in Morocco, MUSIC FROM THE HEART), MFTH IDs, key files, payload construction, private registries, tag-cleaning policy, singles/albums folder conventions, fixed legal metadata, and fixed loudness/DSP settings. UAO identity and legal metadata always come from the current user's profile or explicit project choices.

### 6.3 DSP preservation

The following is a protected historical MFTH reference, not a universal UAO default:

`highpass=f=24,acompressor=threshold=0.85:ratio=1.15:attack=25:release=180,loudnorm=I=-13:TP=-1.15:LRA=11:linear=true`

MFTH V7.6 and V10 contain materially different multiband, mid/side, EQ, exciter, stereo and limiting chains. Keep them as separate historical references; never merge them into an undocumented chain or apply by default.

### 6.4 Migration gate

Before porting any MFTH helper or chain: identify exact source version/purpose; inspect dependencies and side effects; document input/output assumptions; create synthetic fixtures; compare measurements and source hashes; record limitations; expose only as opt-in UAO module/preset after review. Do not modify MFTH repository. Never copy private audio, keys, payloads or registries.

## 7. Security and integrity

Private config under `~/.config/uao-system/`, owner-only permissions and atomic writes. Reject symlinked/malformed config. Source/output trees cannot overlap. No overwrites. Hash before/after. Isolated temporary workspaces. Invoke external processes with argument arrays, bounded logs and timeouts. Never commit secrets, tokens, audio, reports, personal profile or private fingerprint data.

## 8. Compatibility

Python 3.10+ lightweight core. FFmpeg/FFprobe are primary audio adapters. Optional tools: fpcalc/Chromaprint, audiowmark, Mutagen and specialist analysis libraries. Dependency detection is per module; missing watermark support must not disable the library or analysis. Termux is supported; monochrome terminal fallback required.

## 9. Delivery phases

A. Product design: workflow, folders, module contracts and MFTH migration map.
B. App foundation: library, search, selection, contextual menus, module registry, orchestrator, history.
C. Analysis: FFprobe formats, LUFS/LRA/true peak, failure isolation, reports.
D. Processing: Cleaning, Master, Enhance, Compare, Metadata/Artwork, Fingerprint, Watermark, Export.
E. Validation: module/integration/regression/safety/Termux usability tests and release.

UAO is not complete until all required modules work, routine use is possible without command typing, safety tests pass and docs match code.

## 10. Truthful implementation baseline (2026-12-21)

Implemented: Python package/CLI foundation; private configuration/profile validation; source/output separation; read-only library inventory, search and selection; module registry and confirmed orchestrator; private JSON reports; FFprobe metadata adapter; FFmpeg EBU R128 loudness measurement (integrated LUFS, LRA and true peak); WAV standard-library fallback; SHA-256 and source-change detection. The terminal interface remains keyboard-driven.

Capability fallback: without FFprobe, WAV receives basic metadata and other formats remain hash-only. Without FFmpeg, technical metadata remains available but loudness values are omitted. No audio output is rendered by Analyze.

Implemented after the Analyze baseline: Compare is available for exactly two files in reference-then-candidate order. It reports available technical and EBU R128 deltas, format differences, SHA-256 identity and missing-measurement warnings. It is read-only and does not calculate a subjective quality score.

Not implemented: Cleaning, Mastering, Enhance, Metadata/Artwork, Fingerprint, Watermark and Export. External-tool behavior must still be validated on the target Termux device.

Baseline before this update: user-confirmed commit `cd75508`, 27 unit tests passed. This update adds 9 analyzer tests; the combined Termux suite must be run before this update is considered fully validated or published.
