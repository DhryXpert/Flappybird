"""Unit tests for CLI argument parsing and aspect-preserving viewport math."""

import os
import tempfile
import unittest

from flappybird.cli import parse_args
from flappybird.game import Game


class TestCLIAndScaling(unittest.TestCase):
    def test_parse_args_defaults(self):
        args = parse_args([])
        self.assertIsNone(args.difficulty)
        self.assertFalse(args.mute)
        self.assertFalse(args.autopilot)
        self.assertFalse(args.practice)
        self.assertEqual(args.fps, 60)

    def test_parse_args_custom_flags(self):
        args = parse_args(
            [
                "--difficulty",
                "hard",
                "--mute",
                "--seed",
                "99",
                "--autopilot",
                "--practice",
                "--fps",
                "120",
                "--debug",
            ]
        )
        self.assertEqual(args.difficulty, "hard")
        self.assertTrue(args.mute)
        self.assertEqual(args.seed, 99)
        self.assertTrue(args.autopilot)
        self.assertTrue(args.practice)
        self.assertEqual(args.fps, 120)
        self.assertTrue(args.debug)

    def test_viewport_aspect_ratio_preservation(self):
        self.assertEqual(Game.get_viewport_rect(800, 600), (0, 0, 800, 600))
        self.assertEqual(Game.get_viewport_rect(1600, 900), (200, 0, 1200, 900))
        self.assertEqual(Game.get_viewport_rect(800, 1000), (0, 200, 800, 600))

    def test_screen_to_canvas_mapping_at_native_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Game(muted=True, save_path=os.path.join(tmp, "save.json"))
            self.assertEqual(game.screen_to_canvas((400, 300)), (400, 300))


if __name__ == "__main__":
    unittest.main()
