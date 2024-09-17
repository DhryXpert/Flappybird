"""Power-up entities, spawning, rendering, and active timer management."""

import math
import random
from typing import Any, Dict, List, Optional

import pygame

from flappybird.config import FPS, PIPE_SPEED, WHITE

POWERUP_SHIELD = "shield"
POWERUP_SLOWMO = "slowmo"
POWERUP_MINI = "mini"

POWERUP_DEFS = {
    POWERUP_SHIELD: {
        "label": "Shield",
        "symbol": "S",
        "color": (72, 202, 248),
        "duration": 0.0,  # lasts until consumed
    },
    POWERUP_SLOWMO: {
        "label": "Slow-Mo",
        "symbol": "T",
        "color": (182, 128, 255),
        "duration": 6.0,
    },
    POWERUP_MINI: {
        "label": "Mini",
        "symbol": "M",
        "color": (108, 232, 134),
        "duration": 7.0,
    },
}


class PowerUp:
    """Collectible floating power-up orb."""

    def __init__(
        self,
        x: float,
        y: float,
        kind: str = POWERUP_SHIELD,
        radius: int = 14,
        base_speed: float = PIPE_SPEED,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.base_y = float(y)
        self.kind = kind
        self.radius = radius
        self.base_speed = base_speed
        self.phase = 0.0
        self.collected = False
        self.rect = pygame.Rect(int(x - radius), int(y - radius), radius * 2, radius * 2)

    @property
    def spec(self) -> Dict[str, Any]:
        return POWERUP_DEFS[self.kind]

    def update(self, speed_multiplier: float = 1.0, dt: float = 1.0 / FPS) -> None:
        """Move leftward and bob vertically."""
        scale = dt * FPS
        self.x -= self.base_speed * speed_multiplier * scale
        self.phase += dt * 4.0
        self.y = self.base_y + math.sin(self.phase) * 7.0
        self.rect.x = int(self.x - self.radius)
        self.rect.y = int(self.y - self.radius)

    def is_off_screen(self) -> bool:
        return self.x + self.radius < 0

    def draw(
        self,
        screen: pygame.Surface,
        font: Optional[pygame.font.Font] = None,
        high_contrast: bool = False,
    ) -> None:
        """Render colorblind-distinct geometric silhouettes for each pickup type."""
        if self.collected:
            return
        color = self.spec["color"]
        cx, cy = int(self.x), int(self.y)
        r = self.radius
        outline = (255, 255, 255) if not high_contrast else (0, 0, 0)

        if self.kind == POWERUP_SHIELD:
            pts = [
                (cx + int(r * math.cos(a)), cy + int(r * math.sin(a)))
                for a in (i * math.pi / 3.0 for i in range(6))
            ]
            pygame.draw.polygon(screen, color, pts)
            pygame.draw.polygon(screen, outline, pts, 2)
        elif self.kind == POWERUP_SLOWMO:
            pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
            pygame.draw.polygon(screen, color, pts)
            pygame.draw.polygon(screen, outline, pts, 2)
        else:
            pts = [(cx, cy - r), (cx + r, cy + r - 2), (cx - r, cy + r - 2)]
            pygame.draw.polygon(screen, color, pts)
            pygame.draw.polygon(screen, outline, pts, 2)

        if font is not None:
            glyph = font.render(self.spec["symbol"], True, (15, 20, 30))
            rect = glyph.get_rect(center=(cx, cy + (2 if self.kind == POWERUP_MINI else 0)))
            screen.blit(glyph, rect)


class PowerUpManager:
    """Tracks spawned pickups and active timed buffs."""

    def __init__(self) -> None:
        self.pickups: List[PowerUp] = []
        self.has_shield: bool = False
        self.timers: Dict[str, float] = {}  # kind -> remaining seconds

    def reset(self) -> None:
        self.pickups.clear()
        self.has_shield = False
        self.timers.clear()

    def maybe_spawn(
        self,
        x: float,
        y: float,
        base_speed: float = PIPE_SPEED,
        chance: float = 0.18,
        rng: Optional[random.Random] = None,
    ) -> None:
        """Occasionally spawn a random power-up at the given coordinates."""
        rand = rng or random
        if rand.random() < chance:
            kind = rand.choice(list(POWERUP_DEFS.keys()))
            self.pickups.append(PowerUp(x, y, kind=kind, base_speed=base_speed))

    def activate(self, kind: str) -> None:
        """Activate the specified power-up effect."""
        if kind == POWERUP_SHIELD:
            self.has_shield = True
        else:
            self.timers[kind] = POWERUP_DEFS[kind]["duration"]

    def is_active(self, kind: str) -> bool:
        if kind == POWERUP_SHIELD:
            return self.has_shield
        return self.timers.get(kind, 0.0) > 0.0

    def update(self, speed_multiplier: float, dt: float, hitbox: pygame.Rect) -> List[PowerUp]:
        """Update floating pickups, check collection, and tick down active timers."""
        collected_kinds = []
        for pickup in self.pickups[:]:
            pickup.update(speed_multiplier, dt)
            if not pickup.collected and hitbox.colliderect(pickup.rect):
                pickup.collected = True
                self.activate(pickup.kind)
                collected_kinds.append(pickup)
            if pickup.collected or pickup.is_off_screen():
                self.pickups.remove(pickup)

        expired = []
        for kind in list(self.timers.keys()):
            self.timers[kind] -= dt
            if self.timers[kind] <= 0.0:
                expired.append(kind)
        for kind in expired:
            del self.timers[kind]

        return collected_kinds

    def draw_pickups(
        self,
        screen: pygame.Surface,
        font: Optional[pygame.font.Font] = None,
        high_contrast: bool = False,
    ) -> None:
        for pickup in self.pickups:
            pickup.draw(screen, font, high_contrast=high_contrast)

    def draw_hud(self, screen: pygame.Surface, font: pygame.font.Font, x: int = 12, y: int = 72) -> None:
        """Render active Shield badge and timed buff countdown bars."""
        cy = y
        if self.has_shield:
            spec = POWERUP_DEFS[POWERUP_SHIELD]
            label = font.render("SHIELD ACTIVE", True, spec["color"])
            screen.blit(label, (x, cy))
            cy += 24
        for kind, remaining in self.timers.items():
            spec = POWERUP_DEFS[kind]
            duration = max(0.1, spec["duration"])
            ratio = max(0.0, min(1.0, remaining / duration))
            label = font.render(f"{spec['label']} {remaining:.1f}s", True, WHITE)
            screen.blit(label, (x, cy))
            bar_y = cy + 20
            pygame.draw.rect(screen, (40, 44, 52), (x, bar_y, 110, 6))
            pygame.draw.rect(screen, spec["color"], (x, bar_y, int(110 * ratio), 6))
            cy += 32
