"""Unit tests for Practice mode, custom flap keybindings, and state resets."""

import os
import tempfile
import unittest

import pygame

from flappybird.config import PLAYABLE_HEIGHT, PLAYING
from flappybird.entities import Pipe
from flappybird.game import Game


class TestModesAndBindings(unittest.TestCase):
    def test_practice_mode_bounces_without_ending_or_saving(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = os.path.join(tmp, "save.json")
            game = Game(muted=True, save_path=sp)
            game.toggle_practice_mode()
            game.state = PLAYING
            game.score = 15
            game.pipes.append(Pipe(game.bird.x, PLAYABLE_HEIGHT - 120))
            game.update(1.0 / 60.0)
            self.assertEqual(game.state, PLAYING)
            self.assertGreater(game.invuln_timer, 0.0)
            game.save_high_score()
            self.assertEqual(game.storage.get_high_score("normal"), 0)

    def test_custom_flap_key_binding_dispatches(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = os.path.join(tmp, "save.json")
            game = Game(muted=True, save_path=sp)
            # Cycle: all -> space -> up -> w -> j
            for _ in range(4):
                game.cycle_flap_key()
            self.assertEqual(game.get_flap_keys(), (pygame.K_j,))

            game.state = PLAYING
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
            game.handle_events()
            self.assertEqual(game.bird.velocity, 0.0)

            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_j))
            game.handle_events()
            self.assertLess(game.bird.velocity, 0.0)

    def test_reset_game_clears_run_entities_and_counters(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = os.path.join(tmp, "save.json")
            game = Game(muted=True, save_path=sp)
            game.score = 10
            game.run_coins = 4
            game.pipes.append(game.create_pipe())
            game.reset_game()
            self.assertEqual(game.score, 0)
            self.assertEqual(game.run_coins, 0)
            self.assertEqual(len(game.pipes), 0)
            self.assertTrue(game.bird.alive)


if __name__ == "__main__":
    unittest.main()
