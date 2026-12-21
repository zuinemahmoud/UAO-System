# UAO SYSTEM — CONSOLIDATED TEST PLAN

**Rule:** development tests use synthetic audio only. Never test on real user masters. A command existing does not mean its module works.

## A. Current foundation (verified)
- [x] CLI help and command inventory.
- [x] Private local configuration with atomic writes.
- [x] Source/output selection and separation validation.
- [x] Reject identical/nested paths and unsafe destination creation.
- [x] Read-only inventory, SHA-256 and basic WAV properties.
- [x] Optional recursive inventory.
- [x] Synthetic WAV proves source bytes remain unchanged.
- [x] Detect file changes during hashing and reject invalid hash.
- [x] Validate config JSON, types, permissions and profile fields.
- [x] Latest user-provided run: 21 unit tests passed (2026-12-21).
- [x] Latest reported `git diff --check` passed.

## B. Music Library and interaction
- [ ] First run creates `~/UAO-DATA/MUSIC`, `OUTPUT`, `REFERENCES`, `REPORTS`, `TEMP` without moving files.
- [ ] Startup opens Music Library, not command prompt.
- [ ] Search by filename and indexed metadata.
- [ ] Recursive scan restricted to configured roots.
- [ ] Natural sorting, pagination and large-library behavior.
- [ ] Single and multi-track selection.
- [ ] Contextual action menu follows selection.
- [ ] Unsupported actions show a clear disabled reason.
- [ ] Missing Android storage permission is explained.
- [ ] Duplicate warnings never delete/merge files.

## C. Orchestrator and safety
- [ ] Module registry exposes version, dependencies and capabilities.
- [ ] Only explicitly selected modules execute.
- [ ] Per-track failures do not stop other tracks.
- [ ] Source hash captured before/after jobs; changed source invalidates job.
- [ ] Output collision never overwrites.
- [ ] Source/output overlap rejected.
- [ ] Temporary workspace cleaned on success/failure.
- [ ] Atomic final output placement.
- [ ] Private history records exact options, tools, hashes and result.

## D. Analyze
- [x] FFprobe adapter parses container and first audio-stream properties (mocked tests).
- [x] FFmpeg EBU R128 adapter parses integrated LUFS, LRA and true peak (mocked tests).
- [x] Missing-tool fallback: WAV standard-library metadata; non-WAV hash-only.
- [x] Reject symlinks and detect source changes during analysis.
- [x] Nine analyzer unit tests pass locally with mocked external tools.
- [ ] Validate real FFprobe/FFmpeg execution on Termux with synthetic files.
- [ ] WAV, FLAC, MP3, M4A/AAC, AIFF, OGG and Opus via FFprobe on device.
- [ ] Unknown bit depth remains unknown.
- [ ] Duration, codec, sample rate, channels and bitrate validated.
- [x] LUFS, LRA and true peak adapter implemented with FFmpeg EBU R128; real-device integration pending.
- [ ] Corrupt audio reported per track.
- [ ] Missing FFmpeg explains reduced capability without disabling Library.
- [ ] Read-only guarantee verified by source hash.
- [ ] Private report generated without Git exposure.

## E. Cleaning
- [ ] Preview detected issues and proposed corrections before rendering.
- [ ] Each correction independently selectable.
- [ ] No unselected DSP applied.
- [ ] Separate collision-safe output.
- [ ] Source hash unchanged.
- [ ] Output decodes and measurements recorded.
- [ ] Failure leaves source and prior outputs untouched.

## F. Mastering
- [ ] Explicit target profile.
- [ ] DSP chain/parameters visible before confirmation.
- [ ] No hidden EQ, multiband, exciter, saturation, widening or limiter.
- [ ] Measurement/render stages tested.
- [ ] LUFS and true peak measured after encoding.
- [ ] 24-bit/48 kHz FLAC validated when selected.
- [ ] Streaming profile separate from master profile.
- [ ] MFTH chains opt-in only after audit.

## G. Enhance and Compare
- [ ] Enhance effects independent and opt-in.
- [ ] Enhance does not silently duplicate Cleaning/Mastering.
- [x] Compare requires exactly two distinct files and defines reference/candidate order.
- [x] Compare reports available technical and EBU R128 deltas plus SHA-256 identity.
- [x] Compare remains read-only and does not invent a quality score.
- [ ] Validate Compare with real FFprobe/FFmpeg files on Termux.
- [ ] A/B listening level-matched when playback is implemented.

## H. Metadata, artwork, fingerprint, watermark
- [ ] Metadata preview before write; unselected tags preserved.
- [ ] No invented legal/identity metadata.
- [ ] Artwork candidate requires confirmation.
- [ ] Written tags/artwork read back and verified.
- [ ] Fingerprint generation tested with fpcalc.
- [ ] Network identification opt-in.
- [ ] Watermark key never created/replaced automatically.
- [ ] Watermark verification not inferred from exit code alone.
- [ ] Private payloads/keys/registries never enter Git.

## I. Export, history and integration
- [ ] Conversion explains lossy/up-sampling limitations.
- [ ] Output codec/properties verified.
- [ ] Reports include hashes, settings, tool versions, outputs and warnings.
- [ ] Mixed valid/invalid batch completes and reports each track.
- [ ] Library -> selection -> action -> output works without typing commands.
- [ ] Regression suite passes after module integration.
- [ ] Full Termux test suite passes.
- [ ] README, cahier, architecture and changelog match actual code.

## J. Release gate
No release is complete while required modules are placeholders, the selection-first workflow is missing, originals can be overwritten, or test/documentation status is inaccurate.
