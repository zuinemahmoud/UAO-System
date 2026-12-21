import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
import subprocess

from uao.analyzer import analyze_file, detect_tools, measure_loudness, probe_audio, _run
from uao.core import UAOError


class Result:
    def __init__(self, stdout="", stderr="", returncode=0):
        self.stdout, self.stderr, self.returncode = stdout, stderr, returncode


class TestAudioAnalyzer(unittest.TestCase):
    def make_wav(self, path):
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(2); wav.setsampwidth(2); wav.setframerate(48000)
            wav.writeframes(b"\0\0\0\0" * 4800)

    def test_detect_tools_returns_both_adapters(self):
        with patch("uao.analyzer.shutil.which", side_effect=lambda n: "/bin/" + n):
            result = detect_tools()
        self.assertTrue(result["ffprobe"]["available"])
        self.assertTrue(result["ffmpeg"]["available"])

    def test_probe_parses_audio_stream_and_format(self):
        payload = {"streams": [{"codec_type": "audio", "codec_name": "flac",
            "sample_rate": "96000", "channels": 2, "bits_per_raw_sample": "24",
            "duration": "12.5"}], "format": {"format_name": "flac", "bit_rate": "460000"}}
        with patch("uao.analyzer._run", return_value=Result(json.dumps(payload))):
            info = probe_audio(Path("demo.flac"), "/usr/bin/ffprobe")
        self.assertEqual(info["codec"], "flac")
        self.assertEqual(info["sample_rate"], 96000)
        self.assertEqual(info["bits_per_sample"], 24)
        self.assertEqual(info["duration_seconds"], 12.5)

    def test_probe_reports_decode_failure(self):
        with patch("uao.analyzer._run", return_value=Result(stderr="invalid data", returncode=1)):
            info = probe_audio(Path("bad.mp3"), "/usr/bin/ffprobe")
        self.assertIn("error", info)

    def test_loudness_parses_ebu_r128_values(self):
        stderr = 'Input #0\n{\n"input_i": "-14.2", "input_lra": "5.1", "input_tp": "-1.3", "input_thresh": "-24.0", "target_offset": "-0.2"\n}'
        with patch("uao.analyzer._run", return_value=Result(stderr=stderr)):
            info = measure_loudness(Path("track.wav"), "/usr/bin/ffmpeg")
        self.assertEqual(info["integrated_lufs"], -14.2)
        self.assertEqual(info["lra_lu"], 5.1)
        self.assertEqual(info["true_peak_dbtp"], -1.3)

    def test_analyze_without_tools_falls_back_to_wav_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "track.wav"; self.make_wav(path)
            before = path.read_bytes()
            with patch("uao.analyzer.shutil.which", return_value=None):
                report = analyze_file(path)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(report["technical_analysis"], "wav_fallback")
            self.assertEqual(report["status"], "warning")
            self.assertEqual(report["metadata"]["sample_rate"], 48000)
            self.assertFalse(report["loudness"]["available"])
            self.assertTrue(report["read_only"])

    def test_non_wav_without_ffprobe_is_hash_only(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "track.flac"; path.write_bytes(b"synthetic")
            with patch("uao.analyzer.shutil.which", return_value=None):
                report = analyze_file(path)
            self.assertEqual(report["technical_analysis"], "hash_only")
            self.assertEqual(report["status"], "warning")
            self.assertEqual(len(report["sha256"]), 64)

    def test_external_tool_timeout_is_reported_cleanly(self):
        with patch("uao.analyzer.subprocess.run", side_effect=subprocess.TimeoutExpired("ffprobe", 1)):
            with self.assertRaises(UAOError):
                _run(["ffprobe", "-version"], timeout=1)

    def test_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); target = root / "real.wav"; self.make_wav(target)
            link = root / "link.wav"; link.symlink_to(target)
            with self.assertRaises(UAOError):
                analyze_file(link)

    def test_missing_ffmpeg_does_not_erase_probe_metadata(self):
        probe = {"available": True, "codec": "pcm_s16le", "sample_rate": 44100,
                 "channels": 2, "duration_seconds": 1.0}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "track.mp3"; path.write_bytes(b"audio fixture")
            with patch("uao.analyzer.shutil.which", side_effect=lambda n: "/bin/ffprobe" if n == "ffprobe" else None), \
                 patch("uao.analyzer.probe_audio", return_value=probe):
                report = analyze_file(path)
        self.assertEqual(report["metadata"]["codec"], "pcm_s16le")
        self.assertEqual(report["loudness"]["reason"], "FFmpeg absent")
        self.assertEqual(report["status"], "warning")


if __name__ == "__main__":
    unittest.main()
