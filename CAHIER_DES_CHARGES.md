# UAO SYSTEM — CAHIER DES CHARGES

## 1. Identity
Product name: UAO System.
Purpose: universal, international audio-processing software.
MFTH is the first reference profile, not a mandatory identity.
The existing MFTH project remains independent.

## 2. Architecture
One application, one orchestrator and independent modules:
- setup and user profile
- source-folder selection
- output-folder selection
- analyze
- cleaning
- master
- enhance
- compare
- fingerprint
- watermark
- tags and metadata
- reports and status
- interactive terminal interface

## 3. Initial setup
`uao setup` collects information supplied by the user:
artist, studio or label, country, rights holder, copyright preferences,
metadata preferences and processing preferences.
Unknown information must remain empty. Never invent legal information.
Profiles are private local data and must never be committed to Git.

## 4. Workflow
1. Select original audio files or source folder.
2. Select a separate output folder.
3. Analyze the source without modifying it.
4. Run only selected modules: cleaning, master, enhance.
5. Compare original and output without modifying either.
6. Optionally run fingerprint, watermark and tags.
7. Validate output and generate a report.

## 5. Audio integrity
Originals are read-only.
Never overwrite an existing master.
Detect output collisions before processing.
A failed track must be reported clearly.
Tests use synthetic audio, never real masters.

## 6. DSP reference
The existing MFTH DSP chain is protected:
highpass=f=24,acompressor=threshold=0.85:ratio=1.15:attack=25:release=180,loudnorm=I=-13:TP=-1.15:LRA=11:linear=true

Reference targets: -13 LUFS, -1 dBTP, tolerance 0.3.
No additional EQ, saturation, exciter, stereo widening, multiband
processing or limiter without explicit approval.

## 7. Cleaning and Enhance
Cleaning and Enhance are separate modules.
Enhance is not permission to add unapproved DSP.
Every processing operation must be documented and testable.

## 8. Internationalisation
Users can configure their own artist, studio, label, country and rights.
MFTH Studio must never be imposed on other users.
Language and metadata conventions should be configurable.

## 9. Interface
ASCII-only terminal layout, ANSI colours with monochrome fallback,
small progress animations, interactive menus, help bubbles and clear reports.
Must remain lightweight and compatible with Android Termux.

## 10. Migration
Migrate proven functionality from MFTH progressively, after inspection
and testing. Do not copy historical experimental engines.
Do not modify the MFTH repository during UAO development.
