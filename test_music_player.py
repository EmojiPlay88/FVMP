import tempfile
import unittest
from pathlib import Path


from music_player import discover_audio_files, format_seconds, safe_metadata


class PlayerTests(unittest.TestCase):
    def test_discover_audio_files_filters_and_sorts(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "B.mp3").write_bytes(b"")
            (folder / "a.WAV").write_bytes(b"")
            (folder / "cover.jpg").write_bytes(b"")
            nested = folder / "Nested"
            nested.mkdir()
            (nested / "c.OGG").write_bytes(b"")
            self.assertEqual(
                [p.name for p in discover_audio_files(folder)],
                ["a.WAV", "B.mp3", "c.OGG"],
            )

    def test_format_seconds_has_minutes_and_seconds(self):
        self.assertEqual(format_seconds(0), "00:00")
        self.assertEqual(format_seconds(65.8), "01:05")
        self.assertEqual(format_seconds(None), "00:00")

    def test_safe_metadata_uses_filename_when_file_has_no_tags(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "My Song.mp3"
            path.write_bytes(b"not audio")
            metadata = safe_metadata(path)
            self.assertEqual(metadata["title"], "My Song")
            self.assertEqual(metadata["artist"], "Неизвестный исполнитель")
            self.assertEqual(metadata["album"], "Без альбома")
            self.assertEqual(metadata["duration"], 0)
