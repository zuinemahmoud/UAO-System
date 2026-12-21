# UAO Analyze Engine — release notes

## Delivered

- FFprobe metadata adapter: container, codec, duration, sample rate, channels/layout, sample format, exposed bit depth, bitrate and tag presence.
- FFmpeg EBU R128 measurement: integrated LUFS, LRA and true peak. FFmpeg writes to the null muxer; no audio output is generated.
- Graceful fallback: WAV standard-library inspection if FFprobe is absent; hash-only for other formats without FFprobe; omit loudness values if FFmpeg is absent.
- Per-track failure isolation, bounded external-tool timeouts, symlink rejection, SHA-256 and source-change checks.
- Private JSON reports with mode 0600.
- CLI status now shows FFprobe/FFmpeg availability.

## Local validation

- 9 analyzer unit tests passed with mocked external tools.
- Real FFprobe/FFmpeg integration succeeded on synthetic WAV, FLAC, MP3, OGG/Vorbis, Opus, M4A/AAC and AIFF files.
- The real orchestrator produced a private report (0600) and left the synthetic source in place.
- These checks ran in the development container. The combined unit suite and real-tool check must still be run on the user's Termux installation before this update is considered published/device-verified.

## Scope boundary

Analyze is read-only. It does not clean, master, enhance, convert, edit tags, fingerprint, watermark or overwrite audio. FFmpeg and FFprobe are optional system tools, not Python package dependencies.
