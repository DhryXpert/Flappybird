"""Unit tests for procedural audio synthesis and SoundManager."""

import unittest

from flappybird.audio import SoundManager, generate_pcm_samples


class TestAudio(unittest.TestCase):
    def test_generate_pcm_samples_stereo_length(self):
        samples = generate_pcm_samples(440, 100, sample_rate=1000)
        # 100ms at 1000 Hz = 100 mono samples -> 200 stereo samples
        self.assertEqual(len(samples), 200)
        self.assertTrue(any(v != 0 for v in samples))

    def test_toggle_mute(self):
        manager = SoundManager(muted=False)
        self.assertFalse(manager.muted)
        self.assertTrue(manager.toggle_mute())
        self.assertFalse(manager.toggle_mute())

    def test_volume_clamping(self):
        manager = SoundManager(volume=1.5)
        self.assertEqual(manager.volume, 1.0)
        manager.set_volume(-0.4)
        self.assertEqual(manager.volume, 0.0)

    def test_play_muted_and_missing_sound_are_safe(self):
        manager = SoundManager(muted=True)
        manager.play("flap")
        manager.play("nonexistent")


if __name__ == "__main__":
    unittest.main()
