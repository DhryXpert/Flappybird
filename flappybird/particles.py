"""Particle system for flap puffs, feathers, sparkles, and collision bursts."""

import random

import pygame


class Particle:
    """Single short-lived visual particle with velocity, gravity, and fade."""

    def __init__(self, x, y, vx, vy, radius, color, lifetime=0.45, gravity=240.0):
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
    def alive(self):
        return self.age < self.lifetime

    def update(self, dt):
        self.age += dt
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, screen):
        if not self.alive:
            return
        ratio = max(0.0, 1.0 - self.age / self.lifetime)
        r = max(1, int(self.radius * ratio))
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), r)


class ParticleSystem:
    """Manages active particles for flap effects and bursts."""

    def __init__(self, max_particles=200):
        self.particles = []
        self.max_particles = max_particles

    def clear(self):
        self.particles.clear()

    def emit_flap(self, x, y, color=(255, 255, 240)):
        """Spawn gentle puff and feather particles beneath the bird."""
        for _ in range(6):
            vx = random.uniform(-75, -15)
            vy = random.uniform(20, 95)
            r = random.uniform(2.5, 5.0)
            self.particles.append(Particle(x, y, vx, vy, r, color, lifetime=0.35, gravity=160.0))
        self._trim()

    def emit_burst(self, x, y, color=(255, 215, 70), count=14):
        """Spawn radial particles for collisions, coins, or shield breaks."""
        for _ in range(count):
            vx = random.uniform(-180, 180)
            vy = random.uniform(-200, 120)
            r = random.uniform(3.0, 6.0)
            self.particles.append(Particle(x, y, vx, vy, r, color, lifetime=0.55, gravity=380.0))
        self._trim()

    def _trim(self):
        if len(self.particles) > self.max_particles:
            self.particles = self.particles[-self.max_particles :]

    def update(self, dt):
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)
