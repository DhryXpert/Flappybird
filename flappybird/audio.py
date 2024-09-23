"""Procedural audio synthesizer and sound effects manager."""

import array
import math
from typing import Dict, Optional, Sequence

import pygame


def generate_pcm_samples(
    frequency: float,
    duration_ms: int,
    sample_rate: int = 22050,
    amplitude: int = 16000,
    end_frequency: Optional[float] = None,
) -> array.array:
    """Generate stereo 16-bit PCM sine wave samples with smooth fade envelope."""
    samples = max(1, int(duration_ms * sample_rate / 1000))
    buf = array.array("h")
    attack = max(1, int(samples * 0.12))
    release = max(1, int(samples * 0.35))
    freq_end = frequency if end_frequency is None else end_frequency
    phase = 0.0
    for i in range(samples):
        progress = i / max(1, samples - 1)
        inst_freq = frequency + (freq_end - frequency) * progress
        phase += 2.0 * math.pi * inst_freq / sample_rate

        env = 1.0
        if i < attack:
            env = i / attack
        elif i >= samples - release:
            env = max(0.0, (samples - 1 - i) / release)

        val = int(amplitude * env * math.sin(phase))
        buf.append(val)
        buf.append(val)
    return buf


def generate_arpeggio_samples(
    notes: Sequence[float],
    note_ms: int = 75,
    sample_rate: int = 22050,
    amplitude: int = 13500,
) -> array.array:
    """Concatenate multi-note PCM segments for fanfares and pickups."""
    combined = array.array("h")
    for freq in notes:
        combined.extend(
            generate_pcm_samples(freq, note_ms, sample_rate=sample_rate, amplitude=amplitude)
        )
    return combined


class SoundManager:
    """Synthesizes and plays game audio with mute and headless support."""

    def __init__(self, muted: bool = False, volume: float = 0.7) -> None:
        self.muted = muted
        self.volume = max(0.0, min(1.0, volume))
        self.mixer_available: bool = self._init_mixer()
        self.sounds: Dict[str, Optional[pygame.mixer.Sound]] = {}
        self._load_defaults()

    def _init_mixer(self) -> bool:
        if pygame.mixer.get_init():
            return True
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2)
            return True
        except pygame.error:
            return False

    def _load_defaults(self) -> None:
        self.sounds["flap"] = self.synthesize(480, 90, end_frequency=780)
        self.sounds["score"] = self.synthesize(880, 120, end_frequency=1180)
        self.sounds["death"] = self.synthesize(320, 280, end_frequency=110)
        self.sounds["click"] = self.synthesize(640, 55, end_frequency=720)
        self.sounds["coin"] = self.synthesize_arpeggio([988, 1319], note_ms=55)
        self.sounds["powerup"] = self.synthesize_arpeggio([523, 659, 784, 1047], note_ms=55)
        self.sounds["milestone"] = self.synthesize_arpeggio([523, 659, 784, 1047], note_ms=70)
        self.sounds["shield_break"] = self.synthesize(420, 160, end_frequency=180)

    def synthesize(
        self, frequency: float, duration_ms: int, end_frequency: Optional[float] = None
    ) -> Optional[pygame.mixer.Sound]:
        """Create a pygame Sound object or None when mixer is unavailable."""
        if not self.mixer_available or not pygame.mixer.get_init():
            return None
        buf = generate_pcm_samples(frequency, duration_ms, end_frequency=end_frequency)
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(self.volume)
        return sound

    def synthesize_arpeggio(
        self, notes: Sequence[float], note_ms: int = 75
    ) -> Optional[pygame.mixer.Sound]:
        """Create a multi-note pygame Sound object or None when mixer is unavailable."""
        if not self.mixer_available or not pygame.mixer.get_init():
            return None
        buf = generate_arpeggio_samples(notes, note_ms=note_ms)
        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(self.volume)
        return sound

    def set_volume(self, volume: float) -> None:
        """Update playback volume in [0.0, 1.0]."""
        self.volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            if sound is not None:
                sound.set_volume(self.volume)

    def toggle_mute(self) -> bool:
        """Toggle muted state and return the new muted status."""
        self.muted = not self.muted
        return self.muted

    def play(self, name: str) -> None:
        """Play a named sound effect if not muted and mixer is ready."""
        if self.muted:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()
