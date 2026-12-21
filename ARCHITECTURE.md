# UAO SYSTEM — ARCHITECTURE & INTERACTION DESIGN

## 1. Runtime experience

UAO starts in the Music Library. The command line hosts the interface, but normal usage is menu-driven:

`Start -> Music Library -> Search/Browse -> Select track(s) -> Contextual action menu -> Review plan -> Confirm -> Orchestrator -> Module -> Verify -> Output + private report`.

Routine operations must be possible through menu/keyboard selection. Commands remain an optional advanced path.

## 2. Data layout

The app and user data must never share a directory.

```text
~/UAO-System/                 # source code / Git only
~/UAO-DATA/
  MUSIC/                      # default indexed library
  OUTPUT/                     # generated audio, grouped by module/project
  REFERENCES/                 # optional read-only reference tracks
  REPORTS/                    # private job reports
  TEMP/                       # isolated workspaces
~/.config/uao-system/
  profile.json
  settings.json
  library.json
  state.json
```

First-run setup creates missing folders but never imports, moves or deletes audio. Only configured roots are scanned. The index is a cache, not authority: revalidate the real file and hash before processing.

## 3. Module boundaries

| Module | Reads | Writes | Responsibility |
|---|---|---|---|
| Library | configured roots/index | private index | discover/search/select |
| Analyze | source audio | report only | technical/loudness measurements |
| Cleaning | source audio | new audio/report | selected corrective operations |
| Master | source audio | new audio/report | target-driven mastering |
| Enhance | source audio | new audio/report | optional enhancement |
| Compare | source/output | report only | technical/A-B comparison |
| Metadata | source copy | new tagged copy | selected tags/artwork |
| Fingerprint | audio | private fingerprint/report | Chromaprint/optional ID |
| Watermark | audio/private key | new copy/report | add and verify |
| Export | audio | new encoded file | explicit conversion |
| History | private records | private records | traceability |

Modules must not directly invoke each other's private implementation. The orchestrator composes explicitly selected modules through stable request/result objects.

## 4. Standard job model

Request: job ID, selected source identifiers, module/version, user-selected preset/parameters, destination policy and confirmation state.

Result: per-track status (success/warning/skipped/failed), source hashes before/after, output path/hash, measurements, tool versions, warnings/errors with stable codes and completion timestamp.

Never serialize secrets or private profile values into public diagnostics.

## 5. Orchestrator

Validate selection and dependencies; show the operation plan before writes; create isolated per-track workspaces; run only selected modules; catch per-track failures; verify source integrity and output; prevent collisions; atomically finalize valid outputs; persist private history; show a concise summary. DSP belongs to modules, not the orchestrator.

## 6. Safety state machine

`DISCOVERED -> SELECTED -> VALIDATED -> PLAN_SHOWN -> CONFIRMED -> RUNNING -> OUTPUT_VERIFIED -> COMMITTED -> REPORTED`

Failures transition to FAILED per track. Source changes transition to INVALIDATED. Cancellation before writing transitions to CANCELLED. Only OUTPUT_VERIFIED may transition to COMMITTED.

## 7. Dependency adapters

- FFprobe: container/stream metadata.
- FFmpeg: decode, EBU R128 measurement and rendering.
- Mutagen: supported metadata containers.
- fpcalc/Chromaprint: audio fingerprints.
- audiowmark: optional watermark operations.
- Specialist DSP/analysis libraries: optional, capability-gated.

Detect dependencies per module. Use argument arrays, bounded output, timeouts and explicit exit-code checks.

## 8. MFTH migration policy

Inspected the public MFTH README and historical V7.6/V10 source. Reusable patterns include source hashing, FFprobe, EBU R128, verified loudness correction, FLAC/MP3 export, fingerprints, watermark verification, metadata read-back, artwork matching, IDs and per-track fault isolation. MFTH identity, keys, payloads, registries, fixed legal metadata and folder conventions remain outside UAO. Historical DSP chains remain separate opt-in references and require individual audit.

## 9. Implementation sequence

1. Library service and first-run data layout.
2. Menu navigation, search, selection and contextual action menu.
3. Module registry and orchestrator with mock modules.
4. Analyze adapters (FFprobe + EBU R128).
5. Private reports and history.
6. Compare.
7. Metadata/artwork.
8. Cleaning.
9. Mastering and audited optional presets.
10. Enhance.
11. Fingerprint.
12. Watermark.
13. Export/conversion.
14. Batch, regression, safety and Termux usability tests.

Do not keep adding isolated CLI commands before the central library and orchestrator flows exist.
