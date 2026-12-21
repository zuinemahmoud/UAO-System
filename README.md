# UAO System
### Universal Audio Engine

UAO System is an independent, international, modular audio-processing
application designed for artists, producers, studios and labels.

The existing MFTH Audio Engine is the technical reference for a gradual,
controlled migration. The MFTH project remains separate and untouched.

## First launch
    uao
    uao setup

## Commands
    help
    setup
    select
    output
    analyze
    cleaning
    master
    enhance
    compare
    fingerprint
    watermark
    tags
    full edit
    report
    status
    exit

The audio-processing modules are not yet integrated in this initial scaffold.
No mastering or modification of audio is performed by this version.

## Principles
- Original audio files are never overwritten.
- Output is kept separate from source.
- Existing outputs are detected before processing.
- Optional modules run only when selected.
- Development tests use synthetic audio only.
- Private profiles, keys, audio and production reports stay outside Git.
- Lightweight, interactive, colourful ASCII terminal interface.
