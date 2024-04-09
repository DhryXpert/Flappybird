"""Parallax background elements: clouds, skyline, and sky cycle."""

import pygame

from flappybird.config import FPS, WHITE, WIDTH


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
