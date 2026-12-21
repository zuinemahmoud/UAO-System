# UAO SYSTEM — CHANGELOG

This log records verified changes and explicit product decisions. Planned work is not recorded as completed.

## 2026-12-21 — Product design consolidation

### Decisions
- Primary workflow: launch -> Music Library -> search/select track(s) -> contextual action menu -> confirm -> execute -> verify/report.
- Default user data root: `~/UAO-DATA/`, outside Git, with MUSIC, OUTPUT, REFERENCES, REPORTS and TEMP.
- Routine usage must not require command typing; CLI commands remain an advanced option.
- One orchestrated application with independent modules and shared safety services.
- Original audio remains immutable; outputs are separate, collision-safe and verified.
- Cleaning, Mastering and Enhance are distinct.
- MFTH remains a separate project and technical reference, not UAO identity or a universal preset.

### MFTH source inspection
- Inspected the public MFTH README and historical V7.6/V10 source.
- Recorded reusable patterns: FFprobe, FFmpeg EBU R128, SHA-256 source identity, iterative loudness/true-peak validation, FLAC 24-bit/48 kHz and MP3 320 kbps export options, Chromaprint, watermark verification, metadata read-back, artwork matching, unique IDs, registries and per-track failure isolation.
- Recorded MFTH-only elements that must not migrate as universal defaults: artist/studio identity, Made in Morocco signature, keys, payload construction, private registries, fixed legal tags and folder conventions.
- Historical DSP chains differ materially between versions; they remain separate opt-in references pending individual audit.
- No MFTH repository files or user audio were modified.

### Documentation
- Consolidated product requirements and truthful implementation status in `CAHIER_DES_CHARGES.md`.
- Added `ARCHITECTURE.md` with module boundaries, request/result model, library layout, orchestration and job lifecycle.
- Expanded `PLAN_DE_TEST.md` with library, orchestrator, module and release tests.
- Updated `README.md` to distinguish target workflow from current implementation.

### Verified baseline before this documentation update
- Foundation includes private configuration/profile validation, source/output validation, read-only inventory, SHA-256, basic WAV inspection and file-change detection.
- Latest user-provided test run: 21 unit tests passed.
- This documentation update does not claim that the library UI, DSP modules or complete analysis engine have been implemented.


## 2026-12-21 — Universal Analyze engine

### Implemented
- Optional FFprobe adapter for container and audio-stream metadata.
- Optional FFmpeg EBU R128 measurement for integrated LUFS, LRA and true peak; output is discarded through the null muxer.
- Missing-tool fallback, including standard-library WAV inspection and hash-only reporting for other formats without FFprobe.
- Per-track analysis integrated into the orchestrator and advanced CLI.
- Source integrity checks and nine mocked analyzer tests.

### Validation boundary
- Nine new analyzer unit tests passed in the local isolated harness.
- Combined Termux tests and real FFmpeg/FFprobe integration remain pending.
- Analyze performs no cleaning, mastering, enhancement, conversion or tagging.


## 2026-12-21 — Read-only Compare module

### Implemented
- Enabled Compare for exactly two selected files: reference first, candidate second.
- Reports available technical-property, EBU R128 and SHA-256 differences; numeric deltas are candidate minus reference.
- Missing values remain unknown and produce warnings; no subjective quality score is generated.
- Integrated Compare into the library orchestrator and advanced CLI.
- Comparison reports use private atomic JSON output with mode 0600.

### Validation boundary
- Added four synthetic/mock-based comparison tests.
- Real FFprobe/FFmpeg comparison on the target Termux device remains to be validated.
