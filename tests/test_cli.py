import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from uao.cli import COMMANDS
from uao.core import (
    UAOError, analyze_source, find_audio_files, validate_separation,
    save_state, select_output,
)


class TestUAOFoundation(unittest.TestCase):
    def test_planned_commands_are_documented(self):
        expected = {
            "setup", "select", "output", "analyze", "cleaning",
            "master", "enhance", "compare", "fingerprint",
            "watermark", "tags", "full edit", "report", "status", "exit",
        }
        self.assertTrue(expected.issubset(COMMANDS))

    def test_help_commands_exist(self):
        self.assertIn("analyze", COMMANDS)
        self.assertIn("select", COMMANDS)
        self.assertIn("output", COMMANDS)

    def test_state_rejects_non_string_paths(self):
        with self.assertRaises(UAOError):
            from uao.core import _validate_state
            _validate_state({"source": 123})

    def test_state_rejects_relative_paths(self):
        with self.assertRaises(UAOError):
            from uao.core import _validate_state
            _validate_state({"source": "relative/audio"})

    def test_private_config_rejects_non_object_json(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "private-config"
            config.mkdir()
            (config / "state.json").write_text("[]", encoding="utf-8")
            with patch("uao.core.CONFIG_DIR", config), \
                 patch("uao.core.STATE_FILE", config / "state.json"):
                from uao.core import load_state
                with self.assertRaises(UAOError):
                    load_state()

    def test_private_config_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "private-config"
            config.mkdir()
            target = Path(temp) / "outside.json"
            target.write_text("{}", encoding="utf-8")
            (config / "state.json").symlink_to(target)
            with patch("uao.core.CONFIG_DIR", config), \
                 patch("uao.core.STATE_FILE", config / "state.json"):
                from uao.core import load_state
                with self.assertRaises(UAOError):
                    load_state()

    def test_private_config_file_permissions_are_restricted(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "private-config"
            config.mkdir()
            state_file = config / "state.json"
            state_file.write_text("{}", encoding="utf-8")
            state_file.chmod(0o644)
            with patch("uao.core.CONFIG_DIR", config), \
                 patch("uao.core.STATE_FILE", state_file):
                from uao.core import load_state
                load_state()
                self.assertEqual(state_file.stat().st_mode & 0o777, 0o600)

    def test_profile_accepts_known_text_fields(self):
        from uao.cli import _validate_profile
        profile = {"artist": "Artist", "studio": "Studio"}
        self.assertEqual(_validate_profile(profile), profile)

    def test_profile_rejects_unknown_fields(self):
        from uao.cli import _validate_profile
        with self.assertRaises(UAOError):
            _validate_profile({"artist": "Artist", "token": "secret"})

    def test_profile_rejects_non_text_values(self):
        from uao.cli import _validate_profile
        with self.assertRaises(UAOError):
            _validate_profile({"artist": 123})

    def test_profile_rejects_values_over_500_characters(self):
        from uao.cli import _validate_profile
        with self.assertRaises(UAOError):
            _validate_profile({"artist": "A" * 501})

    def test_profile_rejects_null_characters(self):
        from uao.cli import _validate_profile
        with self.assertRaises(UAOError):
            _validate_profile({"artist": "Artist\\x00Name"})

    def test_source_and_output_must_be_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            nested = source / "output"
            source.mkdir()
            nested.mkdir()
            with self.assertRaises(UAOError):
                validate_separation(source, nested)

    def test_nested_output_is_rejected_before_directory_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            source.mkdir()
            config = root / "private-config"

            with patch("uao.core.CONFIG_DIR", config), \
                 patch("uao.core.STATE_FILE", config / "state.json"):
                save_state({"source": str(source)})
                forbidden = source / "exports"

                with self.assertRaises(UAOError):
                    select_output(str(forbidden))

                self.assertFalse(forbidden.exists())

    def test_output_resolver_does_not_create_directories(self):
        from uao.core import resolve_output_directory

        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "not-created" / "exports"
            resolved = resolve_output_directory(str(target))
            self.assertEqual(resolved, target.resolve())
            self.assertFalse(target.exists())

    def test_separate_folders_are_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            output = root / "output"
            source.mkdir()
            output.mkdir()
            validate_separation(source, output)

    def test_analysis_reads_synthetic_wav_without_modifying_it(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            audio = source / "test.wav"
            with wave.open(str(audio), "wb") as wav:
                wav.setnchannels(2)
                wav.setsampwidth(2)
                wav.setframerate(44100)
                wav.writeframes(b"\x00\x00\x00\x00" * 4410)

            before = audio.read_bytes()
            result = analyze_source(source)
            after = audio.read_bytes()

            self.assertEqual(before, after)
            self.assertTrue(result["read_only"])
            self.assertEqual(result["audio_files_found"], 1)
            self.assertEqual(result["files"][0]["wav"]["sample_rate"], 44100)
            self.assertEqual(result["files"][0]["wav"]["compression_type"], "NONE")
            self.assertEqual(result["files"][0]["wav"]["bit_rate_kbps"], 1411.2)
            self.assertEqual(result["files"][0]["technical_analysis"], "available")
            self.assertEqual(len(result["files"][0]["sha256"]), 64)

    def test_changed_file_during_hash_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            audio = source / "changing.mp3"
            audio.write_bytes(b"original")

            def mutate_during_hash(path):
                path.write_bytes(b"changed-content-with-a-different-size")
                return "0" * 64

            with patch("uao.core.sha256_file", side_effect=mutate_during_hash):
                result = analyze_source(source)

            item = result["files"][0]
            self.assertIn("error", item)
            self.assertNotIn("sha256", item)
            self.assertIn("modifié pendant l'analyse", item["error"])

    def test_non_wav_formats_are_reported_as_hash_only(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            (source / "sample.flac").write_bytes(b"synthetic-not-decoded")
            result = analyze_source(source)
            item = result["files"][0]
            self.assertEqual(item["technical_analysis"], "hash_only")
            self.assertEqual(len(item["sha256"]), 64)

    def test_recursive_scan_is_optional(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            nested = root / "nested"
            nested.mkdir()
            (root / "top.mp3").write_bytes(b"synthetic")
            (nested / "inside.mp3").write_bytes(b"synthetic")
            self.assertEqual(len(find_audio_files(root)), 1)
            self.assertEqual(len(find_audio_files(root, recursive=True)), 2)

    def test_non_audio_files_are_ignored(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "notes.txt").write_text("not audio")
            self.assertEqual(analyze_source(root)["audio_files_found"], 0)


if __name__ == "__main__":
    unittest.main()
