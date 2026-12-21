import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from uao.compare import compare_files
from uao.core import UAOError
from uao.library import scan_library
from uao.modules import ModuleRegistry, Orchestrator


class TestCompare(unittest.TestCase):
    def make_wav(self, path, rate=44100, frames=4410):
        with wave.open(str(path), "wb") as audio:
            audio.setnchannels(2); audio.setsampwidth(2); audio.setframerate(rate)
            audio.writeframes(b"\0\0\0\0" * frames)

    def fake_analysis(self, path):
        is_candidate = Path(path).name == "candidate.wav"
        return {
            "file": Path(path).name,
            "sha256": "b" * 64 if is_candidate else "a" * 64,
            "status": "success", "warnings": [],
            "metadata": {"container": "wav", "codec": "pcm_s16le",
                          "duration_seconds": 2.0 if is_candidate else 1.0,
                          "sample_rate": 48000 if is_candidate else 44100,
                          "channels": 2, "bits_per_sample": 16, "bit_rate_bps": 1536000},
            "loudness": {"integrated_lufs": -14.0 if is_candidate else -16.0,
                         "lra_lu": 4.0, "true_peak_dbtp": -1.0},
        }

    def test_comparison_reports_candidate_minus_reference_deltas(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); (root / "reference.wav").write_bytes(b"ref")
            (root / "candidate.wav").write_bytes(b"candidate")
            with patch("uao.compare.analyze_file", side_effect=self.fake_analysis):
                result = compare_files(root / "reference.wav", root / "candidate.wav")
        self.assertEqual(result["technical_differences"]["duration_seconds"]["delta_candidate_minus_reference"], 1.0)
        self.assertEqual(result["technical_differences"]["integrated_lufs"]["delta_candidate_minus_reference"], 2.0)
        self.assertFalse(result["identical_content"])
        self.assertTrue(result["read_only"])
        self.assertNotIn("quality_score", result)

    def test_same_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "same.wav"; path.write_bytes(b"audio")
            with self.assertRaises(UAOError):
                compare_files(path, path)

    def test_orchestrator_requires_exactly_two_tracks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "one.wav"); self.make_wav(root / "two.wav")
            tracks = scan_library(root)
            runner = Orchestrator(root / "reports")
            self.assertTrue(ModuleRegistry().get("compare").available)
            with self.assertRaises(UAOError):
                runner.plan("compare", tracks[:1])

    def test_orchestrator_writes_private_comparison_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "reference.wav"); self.make_wav(root / "candidate.wav", 48000)
            tracks = scan_library(root)
            runner = Orchestrator(root / "reports")
            with patch("uao.modules.compare_files", return_value={"status": "success", "read_only": True}):
                with self.assertRaises(UAOError):
                    runner.execute("compare", tracks, confirmed=False)
                result = runner.execute("compare", tracks, confirmed=True)
            report = Path(result["report_path"])
            self.assertTrue(report.name.startswith("comparison-"))
            self.assertEqual(report.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
