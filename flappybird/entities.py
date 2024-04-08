"""Core game entities: Bird and Pipe."""

import math

import pygame

from flappybird.config import (
    BIRD_SIZE,
    BLACK,
    DARK_GREEN,
    FLAP_STRENGTH,
    FPS,
    GRAVITY,
    GREEN,
    GROUND_HEIGHT,
    PIPE_CAP_HEIGHT,
    PIPE_CAP_WIDTH,
    PIPE_GAP,
    PIPE_SPEED,
    PIPE_WIDTH,
    PLAYABLE_HEIGHT,
    RED,
    WHITE,
    WIDTH,
    YELLOW,
)


class Bird:
    """Player-controlled bird with gravity, flapping, and rotation."""

    def __init__(self, x, y, size=BIRD_SIZE, gravity=GRAVITY, flap_strength=FLAP_STRENGTH):
        self.x = float(x)
        self.y = float(y)
        self.size = size
        self.gravity = gravity
        self.flap_strength = flap_strength
        self.velocity = 0.0
        self.rect = pygame.Rect(int(x), int(y), size, size)
        self.rotation = 0.0
        self.animation_frame = 0.0
        self.animation_speed = 0.2

    @property
    def hitbox(self):
        """Forgiving hitbox inset slightly inside the circular bird sprite."""
        return self.rect.inflate(-6, -6)

    def update(self, dt=1.0 / FPS):
        """Advance bird physics and wing animation by dt seconds."""
        scale = dt * FPS
        self.velocity += self.gravity * scale
        self.y += self.velocity * scale

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        self.rotation = max(-30, min(90, self.velocity * 3))
        self.animation_frame += self.animation_speed * scale

    def flap(self):
        """Apply upward impulse."""
        self.velocity = self.flap_strength

    def draw(self, screen):
        """Render the rotated bird sprite onto the target surface."""
        s = self.size
        bird_surface = pygame.Surface((s, s), pygame.SRCALPHA)

        pygame.draw.circle(bird_surface, YELLOW, (s // 2, s // 2), s // 2)
        pygame.draw.circle(bird_surface, BLACK, (s // 2 + 5, s // 2 - 5), 3)

        wing_offset = int(3 * abs(math.sin(self.animation_frame)))
        pygame.draw.ellipse(bird_surface, WHITE, (5, s // 2 - wing_offset, 8, 6))
        pygame.draw.polygon(
            bird_surface,
            RED,
            [(s, s // 2), (s - 8, s // 2 - 3), (s - 8, s // 2 + 3)],
        )

        rotated = pygame.transform.rotate(bird_surface, self.rotation)
        screen.blit(
            rotated,
            (
                self.x - rotated.get_width() // 2 + s // 2,
                self.y - rotated.get_height() // 2 + s // 2,
            ),
        )


class Pipe:
    """Obstacle pair consisting of top and bottom pipe segments with caps."""

    def __init__(self, x, height, gap=PIPE_GAP, base_speed=PIPE_SPEED):
        self.x = float(x)
        self.height = height
        self.gap = gap
        self.base_speed = base_speed
        self.top_rect = pygame.Rect(int(x), 0, PIPE_WIDTH, height)
        self.bottom_rect = pygame.Rect(
            int(x), height + gap, PIPE_WIDTH, PLAYABLE_HEIGHT - height - gap
        )
        self.top_cap_rect = pygame.Rect(
            int(x) - 10, height - PIPE_CAP_HEIGHT, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.bottom_cap_rect = pygame.Rect(
            int(x) - 10, height + gap, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.passed = False

    def update(self, speed_multiplier=1.0, dt=1.0 / FPS):
        """Scroll pipe leftward by speed * dt."""
        scale = dt * FPS
        self.x -= self.base_speed * speed_multiplier * scale
        ix = int(self.x)
        self.top_rect.x = ix
        self.bottom_rect.x = ix
        self.top_cap_rect.x = ix - 10
        self.bottom_cap_rect.x = ix - 10

    def collides_with(self, hitbox):
        """Return True if the given rect overlaps either pipe body or cap."""
        return (
            hitbox.colliderect(self.top_rect)
            or hitbox.colliderect(self.bottom_rect)
            or hitbox.colliderect(self.top_cap_rect)
            or hitbox.colliderect(self.bottom_cap_rect)
        )

    def draw(self, screen):
        """Render top and bottom pipe bodies and caps."""
        pygame.draw.rect(screen, GREEN, self.top_rect)
        pygame.draw.rect(screen, GREEN, self.bottom_rect)
        pygame.draw.rect(screen, DARK_GREEN, self.top_cap_rect)
        pygame.draw.rect(screen, DARK_GREEN, self.bottom_cap_rect)

    def is_off_screen(self):
        """Return True once the pipe cap has fully scrolled off the left edge."""
        return self.x + PIPE_CAP_WIDTH - 10 < 0


class Ground:
    """Scrolling grass and soil floor synced with pipe speed."""

    def __init__(self, y=PLAYABLE_HEIGHT, height=GROUND_HEIGHT, tile_width=40):
        self.y = y
        self.height = height
        self.tile_width = tile_width
        self.offset = 0.0

    def update(self, speed_multiplier=1.0, dt=1.0 / FPS):
        """Scroll floor stripes leftward at pipe velocity."""
        scale = dt * FPS
        self.offset = (self.offset + PIPE_SPEED * speed_multiplier * scale) % self.tile_width

    def draw(self, screen):
        """Draw soil base, scrolling grass trim, and angled chevron stripes."""
        pygame.draw.rect(screen, (222, 216, 149), (0, self.y, WIDTH, self.height))
        pygame.draw.rect(screen, (115, 191, 46), (0, self.y, WIDTH, 14))
        pygame.draw.line(screen, (85, 130, 30), (0, self.y), (WIDTH, self.y), 2)
        for x in range(-self.tile_width, WIDTH + self.tile_width, self.tile_width):
            sx = int(x - self.offset)
            pygame.draw.polygon(
                screen,
                (155, 215, 70),
                [(sx, self.y + 14), (sx + 16, self.y + 14), (sx + 8, self.y + 2), (sx - 8, self.y + 2)],
            )
