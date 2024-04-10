"""Parallax background elements: clouds, skyline, and sky cycle."""

import pygame

from flappybird.config import FPS, PLAYABLE_HEIGHT, WHITE, WIDTH


class CloudLayer:
    """Delta-time driven multi-depth cloud decoration that freezes on pause."""

    def __init__(self):
        # (x, y, radius_scale, speed_px_per_frame)
        self.clouds = [
            {"x": 90.0, "y": 55, "scale": 0.9, "speed": 0.45},
            {"x": 310.0, "y": 95, "scale": 1.15, "speed": 0.65},
            {"x": 540.0, "y": 70, "scale": 0.8, "speed": 0.35},
            {"x": 730.0, "y": 120, "scale": 1.05, "speed": 0.55},
        ]

    def update(self, dt=1.0 / FPS, speed_multiplier=1.0):
        """Advance cloud positions horizontally by dt."""
        scale = dt * FPS
        for cloud in self.clouds:
            cloud["x"] -= cloud["speed"] * speed_multiplier * scale
            if cloud["x"] < -110:
                cloud["x"] = WIDTH + 70

    def draw(self, screen):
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

    def __init__(self, ground_y=PLAYABLE_HEIGHT):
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

    def update(self, dt=1.0 / FPS, speed_multiplier=1.0):
        """Advance distant silhouettes slowly for parallax depth."""
        scale = dt * FPS
        self.city_offset = (self.city_offset + 0.7 * speed_multiplier * scale) % self.pattern_width
        self.hill_offset = (self.hill_offset + 1.2 * speed_multiplier * scale) % 160

    def draw(self, screen):
        """Draw city silhouette followed by foreground hill curves."""
        city_color = (165, 210, 222)
        hill_color = (122, 196, 124)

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

