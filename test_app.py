import unittest, time, tempfile
from pathlib import Path

import music_player as m
from _test_fixtures import TestAudio


class Integration(TestAudio, unittest.TestCase):
    def import_files(self, a):
        a.add([self.media])
        end = time.time() + 5
        while a.scanning and time.time() < end:
            a.update()
            time.sleep(0.02)
        self.assertEqual(len(a.visible), 5)
        return a.visible[:]

    def test_audio(self):
        for ext in ("mp3", "ogg", "wav", "flac"):
            with self.subTest(ext=ext):
                p = m.Engine()
                p.volume = 0
                try:
                    p.start((self.media / ("Тест." + ext)))
                    time.sleep(0.31)
                    self.assertTrue(0 < p.position < 1)
                    p.pause()
                    p.seek(1.6)
                    time.sleep(0.15)
                    self.assertAlmostEqual(p.position, 1.6, places=2)
                    self.assertFalse(p.ended)
                    p.pause()
                    time.sleep(0.88)
                    self.assertTrue(p.ended)
                finally:
                    p.close()

    def test_ui(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            image = folder / "фото.jpg"
            Image.new("RGB", (400, 300), "cyan").save(image)
            a = m.App(folder)
            a.update()
            a.engine.volume = 0
            self.assertEqual(a.visible, [])
            self.import_files(a)
            a.toggle()
            a.update()
            time.sleep(0.3)
            self.assertGreater(a.engine.position, 0)
            a.toggle()
            a.add([self.media])
            end = time.time() + 5
            while a.scanning and time.time() < end:
                a.update()
                time.sleep(0.02)
            self.assertEqual(len(a.visible), 5)
            k = a.visible[0]
            a.like(k)
            a.create_list("Сон")
            a.to_list(k, "Сон")
            a.show("Сон")
            self.assertEqual(a.visible, [k])
            a.set_theme("Снег")
            a.background(image)
            a.update()
            a.quit_app()
            a = m.App(folder)
            a.update()
            a.show("likes")
            self.assertEqual(a.visible, [k])
            self.assertEqual(a.cfg["theme"], "Снег")
            self.assertIsNotNone(a.photo)
            a.show("Сон")
            self.assertEqual(a.visible, [k])
            a.background(None)
            self.assertIsNone(a.photo)
            a.quit_app()

    def test_transport_controls(self):
        with tempfile.TemporaryDirectory() as d:
            a = m.App(Path(d))
            a.geometry("1130x780")
            a.update()
            a.volume(0)
            tracks = self.import_files(a)

            def tap(x, y):
                for event in ["<ButtonPress-1>", "<ButtonRelease-1>"]:
                    a.cv.event_generate(event, x=x, y=y)
                    a.update()

            try:
                tap(310, 294)
                self.assertEqual(a.current, tracks[0])
                tap(565, 731)
                self.assertTrue(a.engine.paused)
                tap(565, 763)
                self.assertAlmostEqual(
                    a.engine.position, a.engine.duration * 0.5, places=1
                )
                tap(610, 731)
                self.assertEqual(a.current, tracks[1])
                tap(520, 731)
                self.assertEqual(a.current, tracks[0])
                a.engine.seek(a.engine.duration - 0.08)
                time.sleep(0.55)
                a.update()
                self.assertEqual(a.current, tracks[1])
                a.term.set("test")
                a.update()
                self.assertEqual(a.visible, [tracks[0]])
                a.play_first()
                self.assertEqual(a.current, tracks[0])
                a.clear()
                a.update()
                tap(1009, 17)
                self.assertTrue(a.panel)
                tap(298, 432)
                self.assertEqual(a.cfg["theme"], "Сакура")
            finally:
                a.quit_app()

    def test_smooth_transport_and_classic_layout(self):
        from PIL import ImageGrab

        with tempfile.TemporaryDirectory() as d:
            a = m.App(Path(d))
            a.geometry("1280x832")
            a.update()
            try:
                time.sleep(0.1)
                a.update()
                im = ImageGrab.grab(window=a.winfo_id()).convert("RGB")
                self.assertEqual(im.size, (1280, 832))
                shades = im.crop((620, 764, 632, 802)).getcolors(9999)
                self.assertGreater(len(shades), 10)
                self.assertLess(max(im.getpixel((300, 20))), 55)
                self.assertGreater(min(im.getpixel((900, 136))), 215)
                self.assertGreater(
                    len(im.crop((235, 57, 385, 200)).getcolors(40000)), 4
                )
                self.assertEqual(a.title(), "FVMP 1.0")
                self.assertEqual(len(im.crop((1, 1, 12, 34)).getcolors()), 1)
                self.assertLess(len(im.crop((780, 70, 1100, 175)).getcolors(40000)), 10)
                self.assertLess(im.getpixel((190, 512))[0], im.getpixel((215, 512))[0])
            finally:
                a.quit_app()

    def test_detail_picker_and_custom_palette(self):
        with tempfile.TemporaryDirectory() as d:
            a = m.App(Path(d))
            a.update()
            try:
                tracks = self.import_files(a)
                a.details()
                a.update()
                self.assertTrue(a.detail)
                a.details()
                a.create_list("Тест")
                a.open_picker()
                a.update()
                a.pick_song(tracks[2])
                a.update()
                self.assertEqual(a.visible, [tracks[2]])
                a.pick_song(tracks[2])
                self.assertFalse(a.visible)
                a.pick_song(tracks[0])
                a.close_view()
                a.settings()
                a.change_color(5, "#892abb")
                a.update()
                self.assertEqual(a.ac, "#892abb")
                a.set_option("fit", "fit")
                a.update()
            finally:
                a.quit_app()
            a = m.App(Path(d))
            a.update()
            self.assertEqual(a.ac, "#892abb")
            self.assertEqual(a.cfg["fit"], "fit")
            self.assertEqual(a.visible, [tracks[0]])
            a.quit_app()
