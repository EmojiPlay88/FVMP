import tempfile
import time
import unittest
from pathlib import Path

import music_player as m
from _test_fixtures import TestAudio


class LibraryDeletionTests(TestAudio, unittest.TestCase):
    def test_new_library_starts_without_builtin_tracks(self):
        with tempfile.TemporaryDirectory() as temp:
            app = m.App(Path(temp))
            try:
                app.update()
                self.assertEqual(app.page, "all")
                self.assertEqual(app.visible, [])
                self.assertEqual(app.data, {})
            finally:
                app.quit_app()

    def test_remove_imported_track_cleans_library_likes_and_playlists(self):
        with tempfile.TemporaryDirectory() as temp:
            app = m.App(Path(temp))
            try:
                app.add([(self.media / "test.wav")])
                deadline = time.time() + 5
                while app.scanning and time.time() < deadline:
                    app.update()
                    time.sleep(0.02)
                self.assertFalse(app.scanning)
                key = next(iter(app.tracks))
                app.cfg["likes"] = [key]
                app.cfg["lists"] = {"Избранное для удаления": [key]}
                app.page = "all"
                app.filter()

                app.remove_from_library(key, confirm=False)

                self.assertNotIn(key, app.tracks)
                self.assertNotIn(key, app.data)
                self.assertNotIn(key, app.cfg["likes"])
                self.assertNotIn(key, app.cfg["lists"]["Избранное для удаления"])
                self.assertEqual(app.visible, [])
            finally:
                app.quit_app()

    def test_old_profile_keeps_user_music_and_discards_demo(self):
        import json
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            track = (self.media / "test.wav")
            k = str(track)
            (home / "library.json").write_text(
                json.dumps(
                    dict(
                        page="demo",
                        volume=0,
                        likes=["@1", k],
                        tracks={k: m.safe_metadata(track)},
                        lists={"My": ["@2", k], "Keep": [k]},
                        lyrics={"@2": "old", k: "lyrics"},
                    )
                ),
                "utf8",
            )
            app = m.App(home)
            try:
                app.update()
                self.assertEqual(app.visible, [k])
                self.assertEqual(app.cfg["likes"], [k])
                self.assertEqual(app.cfg["lists"]["My"], [k])
                app.show("My")
                app.remove_from_playlist(k)
                self.assertIn(k, app.tracks)
                self.assertEqual(app.cfg["lists"]["Keep"], [k])
                app.show("likes")
                app.play(k)
                with patch.object(m.messagebox, "askyesno", return_value=False):
                    app.remove_from_library(k)
                self.assertIn(k, app.tracks)
                with patch.object(m.messagebox, "askyesno", return_value=True):
                    app.remove_from_library(k)
                self.assertTrue(track.is_file())
                self.assertIsNone(app.current)
                self.assertEqual(app.playlist, [])
                self.assertEqual(app.cfg["lyrics"], {})
            finally:
                app.quit_app()
            state = json.loads((home / "library.json").read_text("utf8"))
            self.assertEqual(state["tracks"], {})
            self.assertEqual(state["lists"], {"My": [], "Keep": []})
            self.assertEqual(state["likes"], [])
