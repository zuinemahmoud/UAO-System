# UAO AI CONTEXT — READ FIRST

> Compact, operational memory for every AI. This file is mandatory at the start of every session.

## IDENTITY / SOURCE OF TRUTH
- Product: **UAO System — Universal Audio Engine**.
- UAO repo: `zuinemahmoud/UAO-System`, branch `main` = source of truth.
- Separate reference repo: `zuinemahmoud/MFTH`. Never modify MFTH while working on UAO.
- User works on Android/Termux. Python >=3.10. Keep core lightweight and local-first.
- Read this file FIRST, then relevant sections of `CAHIER_DES_CHARGES.md`, then inspect current GitHub `main`, latest commit, code and tests. Never ask the user to repeat documented context.

## AUTHORITY / GIT RULES
- User alone authorizes and executes Git commits/pushes from their Termux.
- ChatGPT/Gemini/DeepSeek/other AIs: READ-ONLY on remote repos. They may inspect, reason, prepare patches/tests/docs; no direct push, no Git write credentials.
- Do not alter collaborator/app permissions, branch protection or repo visibility without explicit approval.
- GitHub `main` is authoritative. Do not claim publication until user push and remote verification.
- Never expose or commit tokens, keys, `.env`, profiles, private config, audio, production reports, private fingerprints or local secrets.

## PROJECT GOAL / UX
- One modular audio application: Library → search/browse → select tracks → choose module → review plan → confirm → execute → verify → report.
- Menu/selection workflow is primary; CLI is advanced automation.
- Data separate from code: `~/UAO-DATA/{MUSIC,OUTPUT,REFERENCES,REPORTS,TEMP}`.
- Private config: `~/.config/uao-system/`.
- Originals are immutable; no overwrite, move, rename or delete. No hidden DSP. Missing measurement = unknown. Per-track failures isolated. Local-first; no automatic upload.

## CURRENT BASELINE (last known; VERIFY before relying)
- Last known UAO commit: `64bbd37` — `Add read-only audio comparison module`.
- Last known tests: 40 passed; Termux status clean and synced after that push.
- Implemented: Python package/CLI foundation; private config/profile; source/output separation; read-only library scan/search/selection foundation; module registry/orchestrator/confirmation; private JSON reports; Analyze (FFprobe + FFmpeg EBU R128, WAV fallback, SHA-256/source-change checks); Compare (exactly two files, reference first, candidate second, read-only, technical + loudness deltas).
- Not yet implemented: Cleaning, Master, Enhance, Metadata/Artwork, Fingerprint, Watermark, Export; complete library-first UX remains in progress.
- Never infer present state from this baseline alone: inspect `main` and tests at session start.

## CRITICAL MASTERING DECISION — DO NOT FORGET
- MFTH Audio Engine mastering already exists. **UAO Master must migrate/adapt the existing MFTH V9 engine; do NOT design a new mastering engine from scratch.**
- Primary migration reference: `zuinemahmoud/MFTH`, `mfth-v9.py` (V9). Also inspect `MFTH_AUDIO_ENGINE.py` to understand current central engine/history.
- V10 exists but is NOT the starting point requested for UAO. Do not replace V9 with V10 or blend chains from versions.
- Audit exact V9 functions, DSP chain, parameters, FFmpeg graphs, pass/correction logic, output validation, integrity, dependencies, transactions, failure handling and side effects.
- Preserve V9 DSP unchanged for first port. Improvements require measured comparisons, tests, documentation and explicit approval when sound changes.
- Port DSP/core logic into UAO contracts. Remove MFTH-only paths, fixed artist/studio/copyright identity, MFTH IDs, keys, registries, fixed tags and production folder assumptions. Do not bring MFTH secrets/audio/private records.
- Keep watermark, fingerprint, metadata/artwork and registry functions as separate UAO modules unless explicitly approved otherwise.
- No claim of migration until code is ported, tests pass and source/output integrity is verified.

## MFTH / UAO BOUNDARY
- MFTH is separate and remains untouched.
- Reusable candidates: V9 mastering/DSP, FFprobe, FFmpeg EBU R128, post-render measurement, FLAC verification, SHA-256, collision-safe output, atomic writes, isolated workspaces, per-track error handling.
- Never universalize MFTH identity, legal tags, paths, IDs, keys, registries, presets or fixed loudness targets. UAO uses user/project profiles and explicit choices.
- Never merge DSP chains from V7/V8/V9/V10 without a source-level audit.

## MODULE CONTRACT / SAFETY
- Each module declares version, formats, dependencies, read/write mode, parameters, outputs, verification, errors and tests.
- Orchestrator validates → previews plan → obtains confirmation → runs isolated job → verifies source/output → finalizes collision-free output → writes private report.
- External commands use argument arrays, bounded logs/timeouts; no shell interpolation from user input.
- Test synthetic audio only; do not use real masters as fixtures.
- No overwrite; atomic writes; hash before/after; symlink/path validation; secrets private.
- Analyze and Compare must remain regression-clean after future module integration.

## DOCUMENTATION LOOP — MANDATORY EVERY TASK
1. At task start: read `AI_CONTEXT.md` FIRST; then relevant full cahier sections; inspect latest GitHub commit/files/tests.
2. Before implementation: state exact scope and what is already present; do not duplicate work.
3. During/after work: update BOTH `CAHIER_DES_CHARGES.md` (full dated log) AND this `AI_CONTEXT.md` (compact current state).
4. Record changed files, tests run/results, failures, limitations, next action and verified commit if any.
5. User executes Git commands. After their push, verify remote `main` and update the documented commit.
6. If a context conflict exists, trust latest verified GitHub code + docs, not stale chat summaries. Ask only if a genuine decision is missing.

## DIAGNOSTICS / HANDOFF
- User prefers one consolidated, read-only Termux diagnostic command, not many small commands.
- Diagnostic should save a dated, sanitized report and can publish it only through user's own GitHub CLI session after user sees/authorizes it.
- Never upload audio, keys, tokens, profiles, private settings, local absolute paths or private production reports.
- AI reads the published report from GitHub; user should not need to paste a huge log.

## NEXT TASK
1. Publish and verify this documentation pair and initial sanitized diagnostic.
2. Re-read V9 source from MFTH GitHub and perform a function-by-function migration audit.
3. Build UAO Master as a faithful V9 port, preserving DSP initially.
4. Add synthetic and integration tests; update both docs in the same delivery.
