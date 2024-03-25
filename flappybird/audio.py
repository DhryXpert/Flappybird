"""Procedural audio synthesizer and sound effects manager."""

import array
import math

import pygame


def generate_pcm_samples(frequency, duration_ms, sample_rate=22050, amplitude=16000):
    """Generate stereo 16-bit signed PCM sine wave samples."""
    samples = max(1, int(duration_ms * sample_rate / 1000))
    buf = array.array("h")
    angular = 2.0 * math.pi * frequency / sample_rate
    for i in range(samples):
        val = int(amplitude * math.sin(angular * i))
        buf.append(val)
        buf.append(val)
    return buf


class SoundManager:
    """Synthesizes and plays game audio with mute and headless support."""

    def __init__(self, muted=False, volume=0.7):
        self.muted = muted
        self.volume = max(0.0, min(1.0, volume))
        self.mixer_available = self._init_mixer()
        self.sounds = {}
        self._load_defaults()

    def _init_mixer(self):
        if pygame.mixer.get_init():
            return True
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2)
            return True
        except pygame.error:
            return False

    def _load_defaults(self):
        self.sounds["flap"] = self.synthesize(800, 100)
        self.sounds["score"] = self.synthesize(1000, 150)
        self.sounds["death"] = self.synthesize(200, 300)

    def synthesize(self, frequency, duration_ms):
        """Create a pygame Sound object or None when mixer is unavailable."""
        if not self.mixer_available or not pygame.mixer.get_init():
            return None
        buf = generate_pcm_samples(frequency, duration_ms)
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(self.volume)
        return sound

    def set_volume(self, volume):
        """Update playback volume in [0.0, 1.0]."""
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            if sound is not None:
                sound.set_volume(self.volume)

    def toggle_mute(self):
        """Toggle muted state and return the new muted status."""
        self.muted = not self.muted
        return self.muted

    def play(self, name):
        """Play a named sound effect if not muted and mixer is ready."""
        if self.muted:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()
