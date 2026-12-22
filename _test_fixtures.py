"""Generate test-only sine waves; no downloaded or personal music is needed."""

import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf


class TestAudio:
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        temp = TemporaryDirectory(prefix="fvmp-test-")
        cls.addClassCleanup(temp.cleanup)
        cls.media = Path(temp.name)
        rate = 44100
        sine = 0.36 * np.sin(2 * np.pi * 440 * np.arange(2 * rate) / rate)
        wave = np.column_stack((sine, sine))
        for ext in ("wav", "mp3", "flac", "ogg"):
            with sf.SoundFile(cls.media / f"Тест.{ext}", "w", rate, 2) as out:
                for start in range(0, len(wave), 4096):
                    out.write(wave[start : start + 4096])
        shutil.copyfile(cls.media / "Тест.wav", cls.media / "test.wav")
