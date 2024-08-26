"""Heuristic lookahead AI controller for Autopilot and Attract Mode."""

from flappybird.config import PIPE_WIDTH, PLAYABLE_HEIGHT


class AutopilotController:
    """Computes flap decisions to guide the bird safely through upcoming pipe gaps."""

    def __init__(self, cooldown_seconds=0.14):
        self.cooldown_seconds = cooldown_seconds
        self._cooldown = 0.0

    def reset(self):
        self._cooldown = 0.0

    def next_target_y(self, bird, pipes):
        """Find the center Y of the next unpassed pipe gap, or a safe mid-sky height."""
        upcoming = [p for p in pipes if p.x + PIPE_WIDTH >= bird.x - 4]
        if not upcoming:
            return PLAYABLE_HEIGHT * 0.48
        pipe = min(upcoming, key=lambda p: p.x)
        # Aim slightly below gap center so upward flap impulse doesn't clip top pipe
        return pipe.height + pipe.gap * 0.58 + (pipe.move_dir * 6.0)

    def should_flap(self, bird, pipes, dt):
        """Return True if the AI should flap on this frame."""
        self._cooldown = max(0.0, self._cooldown - dt)
        if self._cooldown > 0.0:
            return False

        target_y = self.next_target_y(bird, pipes)
        bird_center_y = bird.y + bird.size * 0.5
        # Flap if falling below target or already sinking rapidly near target
        if bird_center_y > target_y and bird.velocity > -1.5:
            self._cooldown = self.cooldown_seconds
            return True
        if bird.y + bird.size > PLAYABLE_HEIGHT - 45:
            self._cooldown = self.cooldown_seconds
            return True
        return False
