"""Heuristic lookahead AI controller for Autopilot and Attract Mode."""

from typing import Sequence, Tuple

from flappybird.config import PIPE_CAP_WIDTH, PLAYABLE_HEIGHT
from flappybird.entities import Bird, Pipe


class AutopilotController:
    """Computes flap decisions using ballistic peak prediction to clear pipes."""

    def __init__(self, cooldown_seconds: float = 0.18) -> None:
        self.cooldown_seconds = cooldown_seconds
        self._cooldown = 0.0

    def reset(self) -> None:
        self._cooldown = 0.0

    def next_target_y(self, bird: Bird, pipes: Sequence[Pipe]) -> Tuple[float, float]:
        """Return safe lower-gap target Y and safe ceiling Y for the next pipe."""
        upcoming = [p for p in pipes if p.x + PIPE_CAP_WIDTH - 10 >= bird.x]
        if not upcoming:
            return PLAYABLE_HEIGHT * 0.56, 40.0
        pipe = min(upcoming, key=lambda p: p.x)
        target_y = pipe.height + pipe.gap * 0.76 + (pipe.move_dir * 6.0)
        ceiling_y = pipe.height + 18.0
        return target_y, ceiling_y

    def should_flap(self, bird: Bird, pipes: Sequence[Pipe], dt: float) -> bool:
        """Return True if the AI should flap on this frame."""
        self._cooldown = max(0.0, self._cooldown - dt)
        if self._cooldown > 0.0:
            return False

        target_y, ceiling_y = self.next_target_y(bird, pipes)
        flap_rise = (bird.flap_strength ** 2) / (2.0 * max(0.1, bird.gravity))
        predicted_top = bird.y - flap_rise
        bird_bottom = bird.y + bird.size

        if bird.y + bird.size >= PLAYABLE_HEIGHT - 36:
            self._cooldown = self.cooldown_seconds
            return True

        if bird.y + bird.size * 0.5 >= target_y and predicted_top >= ceiling_y - 10.0:
            self._cooldown = self.cooldown_seconds
            return True

        if bird_bottom >= target_y + 18.0 and bird.velocity > 0.0:
            self._cooldown = self.cooldown_seconds
            return True

        return False
