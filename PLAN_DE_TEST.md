# UAO SYSTEM — TEST PLAN

## Foundation 0.2
- [x] Command inventory and help.
- [x] Private local configuration with atomic writes.
- [x] Source and output folder selection.
- [x] Reject identical or nested source/output folders.
- [x] Reject nested output before creating any destination directory.
- [x] Resolve output paths without filesystem side effects.
- [x] Read-only audio inventory.
- [x] SHA-256 calculation.
- [x] Basic WAV properties via Python standard library.
- [x] Optional recursive scan.
- [x] Synthetic WAV test confirms source bytes remain unchanged.
- [x] Detect file changes during hashing and reject the resulting fingerprint.
- [x] Distinguish WAV technical analysis from hash-only formats.
- [x] Report WAV PCM compression and theoretical bitrate.

- [x] Reject symbolic links and non-regular private configuration files.
- [x] Restrict private configuration permissions to owner-only.
- [x] Validate stored source/output path types and absolute paths.
- [x] Reject malformed JSON configuration objects.

## Remaining
- [x] Validate setup profile fields, types, length limits and forbidden characters.
- [ ] Add format-specific technical analysis for FLAC, MP3, M4A and OGG.
- [ ] Add compare module.
- [ ] Design and approve cleaning and mastering DSP separately.
- [ ] Add real processing only after collision, integrity and failure tests.
- [ ] Add fingerprint, watermark and metadata modules independently.
- [ ] Add private reports and explicit public-safe diagnostics.

## Publication
- [ ] No secrets, keys, audio or private reports in Git.
- [ ] Documentation synchronized with implementation.
- [ ] Tests pass before publication.
