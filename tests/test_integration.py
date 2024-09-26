"""Headless integration tests verifying full state machine and rendering flows."""

import os
import tempfile
import unittest

import pygame

from flappybird.config import GAME_OVER, GET_READY, MENU, PAUSED, PLAYING, SETTINGS, SKINS, STATS
from flappybird.game import Game


class TestHeadlessIntegration(unittest.TestCase):
    def test_full_state_lifecycle_and_overlays(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Game(muted=True, save_path=os.path.join(tmp, "save.json"), seed=101)
            self.assertEqual(game.state, MENU)

            # Visit every overlay screen and render
            for overlay in (SKINS, SETTINGS, STATS, MENU):
                game._open_state(overlay)
                game.update(1.0 / 60.0)
                game.draw()

            # Start run -> GET_READY
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
            game.handle_events()
            self.assertEqual(game.state, GET_READY)
            game.update(1.0 / 60.0)
            game.draw()

            # First flap -> PLAYING
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
            game.handle_events()
            self.assertEqual(game.state, PLAYING)

            # Pause and resume countdown
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
            game.handle_events()
            self.assertEqual(game.state, PAUSED)
            game.draw()

            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
            game.handle_events()
            self.assertEqual(game.state, PLAYING)
            self.assertGreater(game.resume_countdown, 0.0)

            # Finish countdown, enable telemetry, let gravity crash into ground -> GAME_OVER
            game.show_telemetry = True
            for _ in range(300):
                game.update(1.0 / 60.0)
                game.draw()
                if game.state == GAME_OVER:
                    break
            self.assertEqual(game.state, GAME_OVER)

            # SPACE on GAME_OVER returns to MENU
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
            game.handle_events()
            self.assertEqual(game.state, MENU)


if __name__ == "__main__":
    unittest.main()
