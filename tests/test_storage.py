"""Unit tests for JSON save storage and legacy high_score.txt migration."""

import os
import tempfile
import unittest

from flappybird.storage import SaveStorage


class TestSaveStorage(unittest.TestCase):
    def test_legacy_high_score_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            legacy = os.path.join(tmp, "high_score.txt")
            save_path = os.path.join(tmp, "save_data.json")
            with open(legacy, "w", encoding="utf-8") as f:
                f.write("42")
            storage = SaveStorage(path=save_path, legacy_path=legacy)
            self.assertEqual(storage.get_high_score("normal"), 42)
            self.assertEqual(storage.get_high_score("hard"), 0)

    def test_record_run_updates_stats_and_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_path = os.path.join(tmp, "nested", "save_data.json")
            storage = SaveStorage(path=save_path, legacy_path=os.path.join(tmp, "none.txt"))
            new_best = storage.record_run("hard", score=15, pipes_passed=11, coins_earned=2, shields_used=1)
            self.assertTrue(new_best)

            reloaded = SaveStorage(path=save_path, legacy_path=os.path.join(tmp, "none.txt"))
            self.assertEqual(reloaded.get_high_score("hard"), 15)
            self.assertEqual(reloaded.data["coins"], 2)
            self.assertEqual(reloaded.data["stats"]["games_played"], 1)
            self.assertEqual(reloaded.data["stats"]["pipes_passed"], 11)
            self.assertEqual(reloaded.data["stats"]["shields_used"], 1)

    def test_corrupt_json_falls_back_to_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_path = os.path.join(tmp, "save_data.json")
            with open(save_path, "w", encoding="utf-8") as f:
                f.write("{broken json!!!")
            storage = SaveStorage(path=save_path, legacy_path=os.path.join(tmp, "none.txt"))
            self.assertEqual(storage.data["selected_skin"], "classic")
            self.assertEqual(storage.get_high_score("normal"), 0)


if __name__ == "__main__":
    unittest.main()
