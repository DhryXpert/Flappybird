"""Parallax background elements: clouds, skyline, and sky cycle."""

import math
import random
from typing import Dict, List, Tuple

import pygame

from flappybird.config import BLUE, FPS, PLAYABLE_HEIGHT, WHITE, WIDTH, ColorRGB


def lerp_color(c1: ColorRGB, c2: ColorRGB, t: float) -> ColorRGB:
    """Linearly interpolate between two RGB color tuples with t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


class SkyCycle:
    """Smooth Day -> Sunset -> Night cycle driven by player score."""

    DAY_SKY = BLUE
    SUNSET_SKY = (242, 146, 102)
    NIGHT_SKY = (22, 30, 62)

    def __init__(self, seed: int = 42) -> None:
        rng = random.Random(seed)
        self.stars: List[Tuple[int, int, float]] = [
            (rng.randint(15, WIDTH - 15), rng.randint(15, PLAYABLE_HEIGHT // 2), rng.uniform(0.0, 6.28))
            for _ in range(36)
        ]
        self.time_elapsed = 0.0

    def update(self, dt: float = 1.0 / FPS) -> None:
        """Advance star twinkle phase."""
        self.time_elapsed += dt

    def get_sky_state(self, score: int) -> Tuple[ColorRGB, float]:
        """Return (sky_rgb, night_alpha in 0..1) for the given score."""
        # Cycle every 30 points: 0-10 Day->Sunset, 10-20 Sunset->Night, 20-30 Night->Day
        phase = (score % 30) / 10.0
        if phase < 1.0:
            return lerp_color(self.DAY_SKY, self.SUNSET_SKY, phase), 0.0
        if phase < 2.0:
            t = phase - 1.0
            return lerp_color(self.SUNSET_SKY, self.NIGHT_SKY, t), t
        t = phase - 2.0
        return lerp_color(self.NIGHT_SKY, self.DAY_SKY, t), 1.0 - t

    def draw(self, screen: pygame.Surface, score: int = 0) -> float:
        """Fill sky color and render stars + crescent moon during night phases."""
        sky_color, night_factor = self.get_sky_state(score)
        screen.fill(sky_color)
        if night_factor > 0.15:
            for sx, sy, phase in self.stars:
                brightness = int(150 + 105 * math.sin(self.time_elapsed * 3.0 + phase))
                c = max(80, min(255, int(brightness * night_factor)))
                pygame.draw.circle(screen, (c, c, min(255, c + 15)), (sx, sy), 2)
            # Crescent moon
            moon_pos = (WIDTH - 110, 85)
            pygame.draw.circle(screen, (245, 240, 205), moon_pos, 26)
            pygame.draw.circle(screen, sky_color, (moon_pos[0] + 10, moon_pos[1] - 6), 22)
        return night_factor


class CloudLayer:
    """Delta-time driven multi-depth cloud decoration that freezes on pause."""

    def __init__(self) -> None:
        # (x, y, radius_scale, speed_px_per_frame)
        self.clouds: List[Dict[str, float]] = [
            {"x": 90.0, "y": 55, "scale": 0.9, "speed": 0.45},
            {"x": 310.0, "y": 95, "scale": 1.15, "speed": 0.65},
            {"x": 540.0, "y": 70, "scale": 0.8, "speed": 0.35},
            {"x": 730.0, "y": 120, "scale": 1.05, "speed": 0.55},
        ]

    def update(self, dt: float = 1.0 / FPS, speed_multiplier: float = 1.0) -> None:
        """Advance cloud positions horizontally by dt."""
        scale = dt * FPS
        for cloud in self.clouds:
            cloud["x"] -= cloud["speed"] * speed_multiplier * scale
            if cloud["x"] < -110:
                cloud["x"] = WIDTH + 70

    def draw(self, screen: pygame.Surface) -> None:
        """Render soft layered clouds."""
        for cloud in self.clouds:
            cx = int(cloud["x"])
            cy = int(cloud["y"])
            s = cloud["scale"]
            r1 = int(18 * s)
            r2 = int(24 * s)
            r3 = int(17 * s)
            pygame.draw.circle(screen, WHITE, (cx, cy), r1)
            pygame.draw.circle(screen, WHITE, (cx + int(18 * s), cy - int(4 * s)), r2)
            pygame.draw.circle(screen, WHITE, (cx + int(38 * s), cy), r3)


class ParallaxSkyline:
    """Two-layer distant city skyline and rolling hills scrolling behind pipes."""

    def __init__(self, ground_y: int = PLAYABLE_HEIGHT) -> None:
        self.ground_y = ground_y
        self.city_offset = 0.0
        self.hill_offset = 0.0
        self.buildings = [
            (0, 48, 70),
            (54, 38, 105),
            (98, 52, 85),
            (156, 42, 125),
            (204, 58, 65),
            (268, 44, 95),
            (318, 50, 115),
            (374, 40, 80),
        ]
        self.pattern_width = 420

    def update(self, dt: float = 1.0 / FPS, speed_multiplier: float = 1.0) -> None:
        """Advance distant silhouettes slowly for parallax depth."""
        scale = dt * FPS
        self.city_offset = (self.city_offset + 0.7 * speed_multiplier * scale) % self.pattern_width
        self.hill_offset = (self.hill_offset + 1.2 * speed_multiplier * scale) % 160

    def draw(self, screen: pygame.Surface, night_factor: float = 0.0) -> None:
        """Draw city silhouette followed by foreground hill curves."""
        city_color = lerp_color((165, 210, 222), (42, 54, 92), night_factor)
        hill_color = lerp_color((122, 196, 124), (48, 92, 68), night_factor)

        for repeat in range(3):
            base_x = repeat * self.pattern_width - int(self.city_offset)
            for bx, bw, bh in self.buildings:
                x = base_x + bx
                if x + bw < 0 or x > WIDTH:
                    continue
                pygame.draw.rect(screen, city_color, (x, self.ground_y - bh, bw, bh))

        for x in range(-160, WIDTH + 160, 160):
            hx = x - int(self.hill_offset)
            pygame.draw.ellipse(screen, hill_color, (hx, self.ground_y - 38, 190, 76))

