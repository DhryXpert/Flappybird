"""Unit tests for AutopilotController lookahead and flight decisions."""

import os
import tempfile
import unittest

from flappybird.autopilot import AutopilotController
from flappybird.config import PLAYABLE_HEIGHT, PLAYING
from flappybird.entities import Bird, Pipe
from flappybird.game import Game


class TestAutopilot(unittest.TestCase):
    def test_flaps_when_falling_below_gap_target(self):
        ai = AutopilotController(cooldown_seconds=0.1)
        bird = Bird(100, 380)
        bird.velocity = 2.0
        pipe = Pipe(250, 120)
        self.assertTrue(ai.should_flap(bird, [pipe], 1.0 / 60.0))
        # Immediately throttled during cooldown
        self.assertFalse(ai.should_flap(bird, [pipe], 1.0 / 60.0))

    def test_emergency_flap_near_ground(self):
        ai = AutopilotController()
        bird = Bird(100, PLAYABLE_HEIGHT - 28)
        self.assertTrue(ai.should_flap(bird, [], 1.0 / 60.0))

    def test_autopilot_clears_multiple_pipes_headless(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = os.path.join(tmp, "save.json")
            game = Game(muted=True, save_path=sp, seed=42, autopilot=True)
            game.state = PLAYING
            for _ in range(600):
                game.update(1.0 / 60.0)
            self.assertEqual(game.state, PLAYING)
            self.assertGreaterEqual(game.pipes_passed, 3)


if __name__ == "__main__":
    unittest.main()
