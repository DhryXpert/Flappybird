"""Unit tests for UIButton navigation and Bird Skin unlock transactions."""

import os
import tempfile
import unittest

from flappybird.storage import SaveStorage
from flappybird.ui import ButtonGroup, UIButton


class TestUIAndSkins(unittest.TestCase):
    def test_button_group_keyboard_focus_and_click(self):
        triggered = []
        group = ButtonGroup(
            [
                UIButton((10, 10, 100, 30), "First", lambda: triggered.append("first")),
                UIButton((10, 50, 100, 30), "Second", lambda: triggered.append("second")),
            ]
        )
        self.assertEqual(group.focus_index, 0)
        group.move_focus(-1)
        self.assertEqual(group.focus_index, 1)
        group.activate_focused()
        group.handle_click((30, 20))
        self.assertEqual(triggered, ["second", "first"])

    def test_skin_unlock_requires_sufficient_coins(self):
        with tempfile.TemporaryDirectory() as tmp:
            storage = SaveStorage(
                path=os.path.join(tmp, "save.json"),
                legacy_path=os.path.join(tmp, "none.txt"),
            )
            ok, _ = storage.unlock_or_select_skin("bluejay")
            self.assertFalse(ok)
            self.assertEqual(storage.data["selected_skin"], "classic")

            storage.data["coins"] = 7
            ok, msg = storage.unlock_or_select_skin("bluejay")
            self.assertTrue(ok)
            self.assertEqual(msg, "Unlocked")
            self.assertEqual(storage.data["coins"], 2)
            self.assertEqual(storage.data["selected_skin"], "bluejay")


if __name__ == "__main__":
    unittest.main()
