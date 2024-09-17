"""JSON persistence for high scores, coins, unlocked skins, stats, and settings."""

import copy
import json
import os
from typing import Any, Dict, Tuple

from flappybird.config import BIRD_SKINS, HIGH_SCORE_FILE, SAVE_DATA_FILE

DEFAULT_DATA: Dict[str, Any] = {
    "high_scores": {"easy": 0, "normal": 0, "hard": 0},
    "coins": 0,
    "unlocked_skins": ["classic"],
    "selected_skin": "classic",
    "achievements": [],
    "stats": {
        "games_played": 0,
        "pipes_passed": 0,
        "coins_collected": 0,
        "shields_used": 0,
        "best_streak": 0,
    },
    "settings": {
        "difficulty": "normal",
        "muted": False,
        "volume": 0.7,
        "effects": True,
        "show_hitboxes": False,
        "high_contrast": False,
        "flap_key": "all",
    },
}


class SaveStorage:
    """Loads, migrates, updates, and persists player progression as JSON."""

    def __init__(self, path: str = SAVE_DATA_FILE, legacy_path: str = HIGH_SCORE_FILE) -> None:
        self.path = path
        self.legacy_path = legacy_path
        self.data: Dict[str, Any] = self.load()

    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        merged = copy.deepcopy(base)
        for key, value in override.items():
            if isinstance(value, dict) and isinstance(merged.get(key), dict):
                merged[key] = self._deep_merge(merged[key], value)
            else:
                merged[key] = value
        return merged

    def load(self) -> Dict[str, Any]:
        """Load JSON data, migrating legacy high_score.txt if needed."""
        data = copy.deepcopy(DEFAULT_DATA)
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                if isinstance(raw, dict):
                    data = self._deep_merge(DEFAULT_DATA, raw)
            except (OSError, json.JSONDecodeError, TypeError):
                data = copy.deepcopy(DEFAULT_DATA)
        elif os.path.exists(self.legacy_path):
            try:
                with open(self.legacy_path, "r", encoding="utf-8") as f:
                    legacy_score = max(0, int(f.read().strip()))
                data["high_scores"]["normal"] = legacy_score
            except (OSError, ValueError):
                pass
        return data

    def save(self) -> None:
        """Write current progression dictionary to disk."""
        try:
            parent = os.path.dirname(self.path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except OSError:
            pass

    def get_high_score(self, difficulty: str = "normal") -> int:
        return int(self.data["high_scores"].get(difficulty, 0))

    def record_run(
        self,
        difficulty: str,
        score: int,
        pipes_passed: int,
        coins_earned: int,
        shields_used: int = 0,
    ) -> bool:
        """Update per-mode high score and cumulative statistics, returning True on new record."""
        prev_best = self.get_high_score(difficulty)
        is_new_record = score > prev_best
        if is_new_record:
            self.data["high_scores"][difficulty] = score

        self.data["coins"] += max(0, coins_earned)
        stats = self.data["stats"]
        stats["games_played"] += 1
        stats["pipes_passed"] += max(0, pipes_passed)
        stats["coins_collected"] += max(0, coins_earned)
        stats["shields_used"] += max(0, shields_used)
        if pipes_passed > stats.get("best_streak", 0):
            stats["best_streak"] = pipes_passed
        self.save()
        return is_new_record

    def unlock_or_select_skin(self, skin_id: str) -> Tuple[bool, str]:
        """Select skin if unlocked, or spend coins to unlock and select it."""
        if skin_id not in BIRD_SKINS:
            return False, "Unknown skin"
        unlocked = self.data["unlocked_skins"]
        if skin_id in unlocked:
            self.data["selected_skin"] = skin_id
            self.save()
            return True, "Selected"
        cost = BIRD_SKINS[skin_id]["cost"]
        if self.data["coins"] >= cost:
            self.data["coins"] -= cost
            unlocked.append(skin_id)
            self.data["selected_skin"] = skin_id
            self.save()
            return True, "Unlocked"
        return False, "Not enough coins"
