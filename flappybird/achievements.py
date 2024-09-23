"""Medal tiers and achievement progression tracking."""

from typing import Any, Dict, List, Optional, Tuple

import pygame

MEDALS: List[Dict[str, Any]] = [
    {"id": "platinum", "name": "Platinum", "min_score": 100, "color": (210, 238, 255), "rim": (130, 195, 235)},
    {"id": "gold", "name": "Gold", "min_score": 50, "color": (255, 212, 54), "rim": (195, 145, 15)},
    {"id": "silver", "name": "Silver", "min_score": 25, "color": (212, 218, 226), "rim": (135, 145, 158)},
    {"id": "bronze", "name": "Bronze", "min_score": 10, "color": (205, 128, 62), "rim": (135, 76, 30)},
]


def get_medal(score: int) -> Optional[Dict[str, Any]]:
    """Return the highest earned medal dict for the given score, or None."""
    for medal in MEDALS:
        if score >= medal["min_score"]:
            return medal
    return None


def draw_medal(
    surface: pygame.Surface,
    medal: Optional[Dict[str, Any]],
    center: Tuple[int, int],
    font: pygame.font.Font,
) -> None:
    """Render a circular medal badge with ribbon and initial."""
    cx, cy = center
    if medal is None:
        pygame.draw.circle(surface, (60, 68, 82), (cx, cy), 26)
        pygame.draw.circle(surface, (95, 105, 125), (cx, cy), 26, 2)
        return

    pygame.draw.polygon(
        surface,
        (210, 56, 62),
        [(cx - 12, cy - 36), (cx - 2, cy - 36), (cx - 6, cy - 16), (cx - 16, cy - 16)],
    )
    pygame.draw.polygon(
        surface,
        (56, 120, 215),
        [(cx + 2, cy - 36), (cx + 12, cy - 36), (cx + 16, cy - 16), (cx + 6, cy - 16)],
    )
    pygame.draw.circle(surface, medal["color"], (cx, cy), 26)
    pygame.draw.circle(surface, medal["rim"], (cx, cy), 26, 3)
    glyph = font.render(medal["name"][0], True, (30, 32, 38))
    surface.blit(glyph, glyph.get_rect(center=(cx, cy)))


ACHIEVEMENTS = [
    {
        "id": "first_flight",
        "title": "First Flight",
        "desc": "Clear your first pipe",
        "check": lambda data, run: data["stats"]["pipes_passed"] >= 1,
    },
    {
        "id": "bronze_ace",
        "title": "Bronze Ace",
        "desc": "Reach a score of 10 in a run",
        "check": lambda data, run: run["score"] >= 10,
    },
    {
        "id": "coin_hunter",
        "title": "Coin Hunter",
        "desc": "Collect 10 lifetime coins",
        "check": lambda data, run: data["stats"]["coins_collected"] >= 10,
    },
    {
        "id": "shield_survivor",
        "title": "Close Call",
        "desc": "Survive a crash with a Shield",
        "check": lambda data, run: data["stats"]["shields_used"] >= 1,
    },
    {
        "id": "hard_hero",
        "title": "Hard Mode Hero",
        "desc": "Score 10+ on Hard difficulty",
        "check": lambda data, run: run["difficulty"] == "hard" and run["score"] >= 10,
    },
    {
        "id": "gold_legend",
        "title": "Golden Wings",
        "desc": "Score 50+ in a single run",
        "check": lambda data, run: run["score"] >= 50,
    },
]


def evaluate_achievements(
    storage_data: Dict[str, Any], run_summary: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Unlock any newly met achievements on storage_data and return their defs."""
    unlocked = storage_data.setdefault("achievements", [])
    newly_unlocked = []
    for ach in ACHIEVEMENTS:
        if ach["id"] in unlocked:
            continue
        if ach["check"](storage_data, run_summary):
            unlocked.append(ach["id"])
            newly_unlocked.append(ach)
    return newly_unlocked


class AchievementToast:
    """Slide-in banner displaying a newly unlocked achievement."""

    def __init__(self, title: str, desc: str, duration: float = 3.0) -> None:
        self.title = title
        self.desc = desc
        self.duration = duration
        self.age = 0.0

    @property
    def alive(self) -> bool:
        return self.age < self.duration

    def update(self, dt: float) -> None:
        self.age += dt

    def draw(self, surface: pygame.Surface, font_small: pygame.font.Font, width: int = 800) -> None:
        if not self.alive:
            return
        # Slide in for first 0.25s, hold, slide out for last 0.25s
        if self.age < 0.25:
            t = self.age / 0.25
        elif self.age > self.duration - 0.25:
            t = max(0.0, (self.duration - self.age) / 0.25)
        else:
            t = 1.0
        box_w, box_h = 260, 56
        x = width - int((box_w + 16) * t)
        y = 14
        rect = pygame.Rect(x, y, box_w, box_h)
        pygame.draw.rect(surface, (30, 42, 62), rect, border_radius=8)
        pygame.draw.rect(surface, (255, 212, 54), rect, 2, border_radius=8)
        head = font_small.render(f"UNLOCKED: {self.title}", True, (255, 212, 54))
        sub = font_small.render(self.desc, True, (235, 240, 248))
        surface.blit(head, (x + 10, y + 6))
        surface.blit(sub, (x + 10, y + 30))
