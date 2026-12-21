# UAO SYSTEM — CAHIER DES CHARGES

## 1. Identity
UAO System (Universal Audio Engine) is an independent, international,
modular audio application for artists, producers, studios and labels.
MFTH is a technical reference, not a mandatory identity. The MFTH project
must remain separate and untouched.

## 2. Architecture
One application, one orchestrator and independent modules:
setup/profile, source selection, output selection, analyze, cleaning,
master, enhance, compare, fingerprint, watermark, tags, reports and CLI.

## 3. User profile and privacy
Setup collects only information supplied by the user: artist, studio/label,
country, rights holder, copyright preferences, metadata preferences and
processing preferences. Unknown fields remain empty. Never invent legal
information. Profiles and path state remain local under
`~/.config/uao-system`, with restrictive permissions. Never commit them.

## 4. Workflow
1. Select original audio folder.
2. Select a separate output folder.
3. Analyze source read-only.
4. Run only explicitly selected modules: cleaning, master, enhance.
5. Compare original and output read-only.
6. Optionally run fingerprint, watermark and tags.
7. Validate output and generate a private report.

## 5. Folder and audio integrity
Originals are read-only. Source and output must not be identical or nested.
Never overwrite an existing master. Detect collisions before processing. Validate destination paths before creating directories; rejected nested paths must leave the source tree unchanged.
A failed track must be reported without blocking unrelated tracks.
Tests use synthetic audio only.

## 6. Current Foundation 0.2
Implemented: private configuration writes, source selection, destination
selection, source/output separation checks, audio inventory, SHA-256 and
basic WAV inspection, private configuration validation, restrictive file permissions and validated profile fields. `analyze` is read-only and rejects a hash if file
metadata changes during reading. Non-WAV formats are inventoried and hashed
without claiming unsupported technical decoding. Recursive scanning is opt-in.
Other audio commands remain inactive placeholders.

## 7. DSP reference and approval
The existing MFTH DSP chain is protected and is not automatically imported:
`highpass=f=24,acompressor=threshold=0.85:ratio=1.15:attack=25:release=180,loudnorm=I=-13:TP=-1.15:LRA=11:linear=true`

Reference targets: -13 LUFS, -1 dBTP, tolerance 0.3.
No additional EQ, saturation, exciter, stereo widening, multiband processing
or limiter without explicit approval. UAO mastering architecture and defaults
require separate design and tests.

## 8. Cleaning and Enhance
Cleaning and Enhance are separate modules. Enhance is not permission to add
unapproved DSP. Every processing operation must be documented and testable.

## 9. Interface and internationalisation
ASCII-first terminal interface, ANSI colours with monochrome fallback,
clear progress and reports, lightweight and compatible with Termux.
User identity, language and metadata conventions must be configurable.
MFTH Studio must never be imposed on other users.

## 10. Migration
Migrate proven functionality from MFTH progressively, after inspection and
testing. Do not copy historical experimental engines. Do not modify the
MFTH repository during UAO development.
