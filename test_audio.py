"""Check generated sounds and mute persistence without using the speakers."""
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from arcade_sound import ArcadeSound, NOTES, synth


class AudioTests(unittest.TestCase):
    def test_effects_are_distinct_playable_wavs(self):
        clips = {synth(name) for name in NOTES}
        self.assertEqual(len(clips), len(NOTES))
        for clip in clips:
            with wave.open(io.BytesIO(clip)) as wav:
                self.assertEqual(wav.getparams()[:3], (1, 1, 16000))
                self.assertGreater(len(set(wav.readframes(wav.getnframes()))), 1)

    def test_mute_survives_restart_and_skips_playback(self):
        with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)):
            first = ArcadeSound()
            self.assertTrue(first.enabled)
            first.toggle()
            second = ArcadeSound()
            self.assertFalse(second.enabled)
            second.play("start")
            self.assertIsNone(second.worker)
            with patch.object(second, "play") as feedback:
                second.toggle()
                feedback.assert_called_once_with("select")
            self.assertTrue(ArcadeSound().enabled)
