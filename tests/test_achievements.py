"""Unit tests for medals, achievements, toasts, and seeded runs."""

import os
import tempfile
import unittest

from flappybird.achievements import AchievementToast, evaluate_achievements, get_medal
from flappybird.game import Game
from flappybird.storage import SaveStorage


class TestAchievementsAndSeeded(unittest.TestCase):
    def test_medal_thresholds(self):
        self.assertIsNone(get_medal(9))
        self.assertEqual(get_medal(10)["id"], "bronze")
        self.assertEqual(get_medal(25)["id"], "silver")
        self.assertEqual(get_medal(50)["id"], "gold")
        self.assertEqual(get_medal(100)["id"], "platinum")

    def test_evaluate_achievements_unlocks_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            storage = SaveStorage(
                path=os.path.join(tmp, "save.json"),
                legacy_path=os.path.join(tmp, "none.txt"),
            )
            storage.record_run("hard", score=12, pipes_passed=10, coins_earned=10, shields_used=1)
            first = evaluate_achievements(
                storage.data, {"score": 12, "pipes_passed": 10, "difficulty": "hard"}
            )
            ids = {a["id"] for a in first}
            self.assertEqual(
                ids, {"first_flight", "bronze_ace", "coin_hunter", "shield_survivor", "hard_hero"}
            )
            second = evaluate_achievements(
                storage.data, {"score": 12, "pipes_passed": 10, "difficulty": "hard"}
            )
            self.assertEqual(second, [])

    def test_toast_lifecycle(self):
        toast = AchievementToast("Bronze Ace", "Score 10", duration=1.0)
        self.assertTrue(toast.alive)
        toast.update(1.1)
        self.assertFalse(toast.alive)

    def test_seeded_runs_produce_identical_pipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = os.path.join(tmp, "save.json")
            g1 = Game(muted=True, save_path=sp, seed=777)
            g2 = Game(muted=True, save_path=sp, seed=777)
            seq1 = [g1.create_pipe().height for _ in range(8)]
            seq2 = [g2.create_pipe().height for _ in range(8)]
            self.assertEqual(seq1, seq2)


if __name__ == "__main__":
    unittest.main()
