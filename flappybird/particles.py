"""Particle system for flap puffs, feathers, sparkles, and collision bursts."""

import random
from typing import List, Tuple

import pygame

ColorRGB = Tuple[int, int, int]


class Particle:
    """Single short-lived visual particle with velocity, gravity, and fade."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: float,
        color: ColorRGB,
        lifetime: float = 0.45,
        gravity: float = 240.0,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.radius = float(radius)
        self.color = color
        self.lifetime = float(lifetime)
        self.age = 0.0
        self.gravity = gravity

    @property
    def alive(self) -> bool:
        return self.age < self.lifetime

    def update(self, dt: float) -> None:
        self.age += dt
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, screen: pygame.Surface) -> None:
        if not self.alive:
            return
        ratio = max(0.0, 1.0 - self.age / self.lifetime)
        r = max(1, int(self.radius * ratio))
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)


class ParticleSystem:
    """Manages active particles for flap effects and bursts."""

    def __init__(self, max_particles: int = 200) -> None:
        self.particles: List[Particle] = []
        self.max_particles = max_particles

    def clear(self) -> None:
        self.particles.clear()

    def emit_flap(self, x: float, y: float, color: ColorRGB = (255, 255, 240)) -> None:
        """Spawn gentle puff and feather particles beneath the bird."""
        for _ in range(6):
            vx = random.uniform(-75, -15)
            vy = random.uniform(20, 95)
            r = random.uniform(2.5, 5.0)
            self.particles.append(Particle(x, y, vx, vy, r, color, lifetime=0.35, gravity=160.0))
        self._trim()

    def emit_burst(self, x: float, y: float, color: ColorRGB = (255, 215, 70), count: int = 14) -> None:
        """Spawn radial particles for collisions, coins, or shield breaks."""
        for _ in range(count):
            vx = random.uniform(-180, 180)
            vy = random.uniform(-200, 120)
            r = random.uniform(3.0, 6.0)
            self.particles.append(Particle(x, y, vx, vy, r, color, lifetime=0.55, gravity=380.0))
        self._trim()

    def _trim(self) -> None:
        if len(self.particles) > self.max_particles:
            self.particles = self.particles[-self.max_particles :]

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, screen: pygame.Surface) -> None:
        for p in self.particles:
            p.draw(screen)


class ScorePopup:
    """Floating text popup (+1, +2, etc.) that rises and fades out."""

    def __init__(
        self,
        x: float,
        y: float,
        text: str = "+1",
        color: ColorRGB = (255, 255, 255),
        lifetime: float = 0.75,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.lifetime = lifetime
        self.age = 0.0

    @property
    def alive(self) -> bool:
        return self.age < self.lifetime

    def update(self, dt: float) -> None:
        self.age += dt
        self.y -= 48.0 * dt

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        if not self.alive:
            return
        alpha = max(0, min(255, int(255 * (1.0 - self.age / self.lifetime))))
        shadow = font.render(self.text, True, (20, 20, 20))
        surf = font.render(self.text, True, self.color)
        shadow.set_alpha(alpha)
        surf.set_alpha(alpha)
        pos = (int(self.x), int(self.y))
        screen.blit(shadow, (pos[0] + 2, pos[1] + 2))
        screen.blit(surf, pos)

