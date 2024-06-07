"""Unit tests for difficulty modes, moving pipes, coins, and power-ups."""

import unittest

from flappybird.config import DIFFICULTIES, GAME_OVER, PLAYING, PLAYABLE_HEIGHT
from flappybird.entities import Coin, Pipe
from flappybird.game import Game
from flappybird.powerups import (
    POWERUP_MINI,
    POWERUP_SHIELD,
    POWERUP_SLOWMO,
    PowerUp,
    PowerUpManager,
)


class TestGameplayFeatures(unittest.TestCase):
    def test_difficulty_presets_differ_meaningfully(self):
        self.assertGreater(DIFFICULTIES["easy"]["pipe_gap"], DIFFICULTIES["normal"]["pipe_gap"])
        self.assertGreater(DIFFICULTIES["normal"]["pipe_gap"], DIFFICULTIES["hard"]["pipe_gap"])
        self.assertLess(DIFFICULTIES["easy"]["pipe_speed"], DIFFICULTIES["hard"]["pipe_speed"])

    def test_oscillating_pipe_stays_within_safe_bounds(self):
        pipe = Pipe(400, 100, gap=160, move_speed=4.0)
        for _ in range(120):
            pipe.update(speed_multiplier=1.0, dt=1.0 / 60.0)
            self.assertGreaterEqual(pipe.height, pipe.min_height)
            self.assertLessEqual(pipe.height, pipe.max_height)

    def test_coin_collection_grants_bonus_score(self):
        game = Game(muted=True)
        game.state = PLAYING
        game.coins.append(Coin(game.bird.x + 12, game.bird.y + 12))
        game.update(1.0 / 60.0)
        self.assertEqual(game.run_coins, 1)
        self.assertEqual(game.score, 2)

    def test_powerup_timer_expiration(self):
        mgr = PowerUpManager()
        mgr.activate(POWERUP_SLOWMO)
        self.assertTrue(mgr.is_active(POWERUP_SLOWMO))
        mgr.update(1.0, 10.0, Coin(999, 999).rect)
        self.assertFalse(mgr.is_active(POWERUP_SLOWMO))

    def test_shield_absorbs_pipe_collision_and_mini_shrinks_bird(self):
        game = Game(muted=True)
        game.state = PLAYING
        game.powerups.pickups.append(
            PowerUp(game.bird.x + 10, game.bird.y + 10, POWERUP_SHIELD)
        )
        game.powerups.activate(POWERUP_MINI)
        game.pipes.append(Pipe(game.bird.x, PLAYABLE_HEIGHT - 120))
        game.update(1.0 / 60.0)
        self.assertEqual(game.state, PLAYING)
        self.assertFalse(game.powerups.has_shield)
        self.assertGreater(game.invuln_timer, 0.0)
        self.assertLess(game.bird.size, game.bird.base_size)

    def test_unshielded_pipe_hit_ends_game(self):
        game = Game(muted=True)
        game.state = PLAYING
        game.pipes.append(Pipe(game.bird.x, PLAYABLE_HEIGHT - 120))
        game.update(1.0 / 60.0)
        self.assertEqual(game.state, GAME_OVER)


if __name__ == "__main__":
    unittest.main()
