"""Medal tiers and achievement progression tracking."""

import pygame

MEDALS = [
    {"id": "platinum", "name": "Platinum", "min_score": 100, "color": (210, 238, 255), "rim": (130, 195, 235)},
    {"id": "gold", "name": "Gold", "min_score": 50, "color": (255, 212, 54), "rim": (195, 145, 15)},
    {"id": "silver", "name": "Silver", "min_score": 25, "color": (212, 218, 226), "rim": (135, 145, 158)},
    {"id": "bronze", "name": "Bronze", "min_score": 10, "color": (205, 128, 62), "rim": (135, 76, 30)},
]


def get_medal(score):
    """Return the highest earned medal dict for the given score, or None."""
    for medal in MEDALS:
        if score >= medal["min_score"]:
            return medal
    return None


def draw_medal(surface, medal, center, font):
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
