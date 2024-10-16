"""Edge-case tests for dt clamping, resize bounds, and simultaneous collisions."""

import os
import tempfile
import unittest

from flappybird.config import PIPE_WIDTH, PLAYING
from flappybird.entities import Bird, Coin, Pipe
from flappybird.game import Game
from flappybird.powerups import POWERUP_SHIELD


class TestEdgeCases(unittest.TestCase):
    def test_zero_and_negative_dt_do_not_corrupt_bird(self):
        bird = Bird(100, 250)
        bird.update(dt=0.0)
        self.assertEqual(bird.y, 250.0)
        bird.update(dt=-1.5)
        self.assertEqual(bird.y, 250.0)

    def test_extreme_window_resize_stays_valid(self):
        vx, vy, vw, vh = Game.get_viewport_rect(0, 0)
        self.assertGreaterEqual(vw, 1)
        self.assertGreaterEqual(vh, 1)
        self.assertGreaterEqual(vx, 0)
        self.assertGreaterEqual(vy, 0)

    def test_shield_bounces_off_ceiling_safely(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Game(muted=True, save_path=os.path.join(tmp, "save.json"))
            game.powerups.activate(POWERUP_SHIELD)
            game.state = PLAYING
            game.bird.y = -10.0
            game.bird.rect.y = -10
            game.update(1.0 / 60.0)
            self.assertEqual(game.state, PLAYING)
            self.assertFalse(game.powerups.has_shield)
            self.assertGreater(game.bird.y, 0.0)

    def test_simultaneous_coin_pickup_and_pipe_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Game(muted=True, save_path=os.path.join(tmp, "save.json"))
            game.state = PLAYING
            pipe = Pipe(game.bird.x - PIPE_WIDTH - 2, 100)
            game.pipes.append(pipe)
            game.coins.append(Coin(game.bird.x + 10, game.bird.y + 10))
            game.update(1.0 / 60.0)
            self.assertEqual(game.pipes_passed, 1)
            self.assertEqual(game.run_coins, 1)
            self.assertEqual(game.score, 3)


if __name__ == "__main__":
    unittest.main()
