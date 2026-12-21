import tempfile
import unittest
import wave
from pathlib import Path

from uao.library import ensure_data_layout, scan_library, search_tracks
from uao.modules import ModuleRegistry, Orchestrator
from uao.core import UAOError


class TestLibraryFoundation(unittest.TestCase):
    def make_wav(self, path):
        with wave.open(str(path), "wb") as audio:
            audio.setnchannels(2); audio.setsampwidth(2); audio.setframerate(44100)
            audio.writeframes(b"\0\0\0\0" * 4410)

    def test_data_layout_creates_only_named_folders(self):
        with tempfile.TemporaryDirectory() as temp:
            folders = ensure_data_layout(Path(temp) / "data")
            self.assertEqual(set(folders), {"MUSIC", "OUTPUT", "REFERENCES", "REPORTS", "TEMP"})
            self.assertTrue(all(path.is_dir() for path in folders.values()))

    def test_library_scan_is_read_only_and_natural_sorted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "track10.wav"); self.make_wav(root / "track2.wav")
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            tracks = scan_library(root)
            self.assertEqual([t.name for t in tracks], ["track2.wav", "track10.wav"])
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
            self.assertEqual(tracks[0].sample_rate, 44100)

    def test_search_matches_filename(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "Ambient.wav"); self.make_wav(root / "Drums.wav")
            self.assertEqual([t.name for t in search_tracks(scan_library(root), "ambient")], ["Ambient.wav"])

    def test_registry_exposes_analyze_and_compare_as_available(self):
        registry = ModuleRegistry()
        self.assertTrue(registry.get("analyze").available)
        self.assertTrue(registry.get("compare").available)
        self.assertFalse(registry.get("master").available)

    def test_unavailable_module_is_rejected_before_execution(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "track.wav")
            track = scan_library(root)[0]
            runner = Orchestrator(root / "reports")
            with self.assertRaises(UAOError):
                runner.plan("master", [track])

    def test_analysis_requires_confirmation_and_writes_private_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); self.make_wav(root / "track.wav")
            track = scan_library(root)[0]
            runner = Orchestrator(root / "reports")
            with self.assertRaises(UAOError):
                runner.execute("analyze", [track])
            result = runner.execute("analyze", [track], confirmed=True)
            reports = list((root / "reports").glob("*.json"))
            self.assertIn(result["results"][0]["status"], {"success", "warning"})
            self.assertEqual(len(reports), 1)
            self.assertEqual(reports[0].stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
