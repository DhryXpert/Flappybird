"""Core game entities: Bird and Pipe."""

import math

import pygame

from flappybird.config import (
    BIRD_SIZE,
    BIRD_SKINS,
    BLACK,
    FLAP_STRENGTH,
    FPS,
    GRAVITY,
    GROUND_HEIGHT,
    MAX_DT,
    PIPE_CAP_HEIGHT,
    PIPE_CAP_WIDTH,
    PIPE_GAP,
    PIPE_SPEED,
    PIPE_WIDTH,
    PLAYABLE_HEIGHT,
    WHITE,
    WIDTH,
)


class Bird:
    """Player-controlled bird with gravity, flapping, and rotation."""

    def __init__(
        self,
        x: float,
        y: float,
        size: int = BIRD_SIZE,
        gravity: float = GRAVITY,
        flap_strength: float = FLAP_STRENGTH,
        skin_id: str = "classic",
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.base_size = size
        self.size = size
        self.gravity = gravity
        self.flap_strength = flap_strength
        self.skin_id = skin_id if skin_id in BIRD_SKINS else "classic"
        self.velocity = 0.0
        self.rect = pygame.Rect(int(x), int(y), size, size)
        self.rotation = 0.0
        self.animation_frame = 0.0
        self.animation_speed = 0.25
        self.blink_timer = 0.0
        self.alive = True
        self.base_y = float(y)
        self.hover_phase = 0.0

    @property
    def hitbox(self) -> pygame.Rect:
        """Forgiving hitbox inset slightly inside the circular bird sprite."""
        inset = max(2, self.size // 4)
        return self.rect.inflate(-inset, -inset)

    def set_scale(self, factor: float = 1.0) -> None:
        """Resize bird sprite and rect around current position (for Mini power-up)."""
        new_size = max(12, int(self.base_size * factor))
        if new_size != self.size:
            self.size = new_size
            self.rect.width = new_size
            self.rect.height = new_size

    def hover(self, dt: float = 1.0 / FPS) -> None:
        """Bob gently in place during the Get Ready state."""
        scale = dt * FPS
        self.hover_phase += dt * 4.2
        self.y = self.base_y + math.sin(self.hover_phase) * 8.0
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        self.rotation = math.sin(self.hover_phase) * 6.0
        self.animation_frame += self.animation_speed * scale
        self.blink_timer = (self.blink_timer + dt) % 3.2

    def update(self, dt: float = 1.0 / FPS) -> None:
        """Advance bird physics and wing animation by dt seconds."""
        dt = max(0.0, min(MAX_DT, dt))
        scale = dt * FPS
        self.velocity += self.gravity * scale
        self.y += self.velocity * scale

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        self.rotation = max(-30, min(90, self.velocity * 3))
        self.animation_frame += self.animation_speed * scale
        self.blink_timer = (self.blink_timer + dt) % 3.2

    def flap(self) -> None:
        """Apply upward impulse."""
        self.velocity = self.flap_strength

    def draw(self, screen: pygame.Surface) -> None:
        """Render the rotated bird sprite with active skin palette and blinking eye."""
        s = self.size
        pad = 6
        surf_size = s + pad * 2
        bird_surface = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)
        cx = surf_size // 2
        cy = surf_size // 2
        r = s // 2
        skin = BIRD_SKINS.get(self.skin_id, BIRD_SKINS["classic"])

        # Outer outline + main body + subtle highlight
        pygame.draw.circle(bird_surface, (35, 35, 45), (cx, cy), r + 1)
        pygame.draw.circle(bird_surface, skin["body"], (cx, cy), r)
        pygame.draw.circle(bird_surface, skin["highlight"], (cx - 2, cy - 3), max(4, r // 2))

        # Animated wing
        wing_offset = int(3 * math.sin(self.animation_frame))
        pygame.draw.ellipse(
            bird_surface, skin["wing"], (cx - r + 2, cy - 2 + wing_offset, 11, 7)
        )
        pygame.draw.ellipse(
            bird_surface, (60, 60, 80), (cx - r + 2, cy - 2 + wing_offset, 11, 7), 1
        )

        # Eye (normal blink or dizzy X when crashed)
        eye_x, eye_y = cx + 4, cy - 4
        if not self.alive:
            pygame.draw.circle(bird_surface, WHITE, (eye_x, eye_y), 4)
            pygame.draw.line(bird_surface, BLACK, (eye_x - 2, eye_y - 2), (eye_x + 2, eye_y + 2), 2)
            pygame.draw.line(bird_surface, BLACK, (eye_x + 2, eye_y - 2), (eye_x - 2, eye_y + 2), 2)
        elif self.blink_timer > 3.05:
            pygame.draw.line(bird_surface, BLACK, (eye_x - 3, eye_y), (eye_x + 3, eye_y), 2)
        else:
            pygame.draw.circle(bird_surface, WHITE, (eye_x, eye_y), 4)
            pygame.draw.circle(bird_surface, BLACK, (eye_x + 1, eye_y), 2)

        # Beak
        pygame.draw.polygon(
            bird_surface,
            skin["beak"],
            [(cx + r + 5, cy + 1), (cx + r - 3, cy - 3), (cx + r - 3, cy + 4)],
        )

        rotated = pygame.transform.rotate(bird_surface, -self.rotation)
        screen.blit(
            rotated,
            (
                self.x - rotated.get_width() // 2 + s // 2,
                self.y - rotated.get_height() // 2 + s // 2,
            ),
        )


class Pipe:
    """Obstacle pair consisting of top and bottom pipe segments with caps."""

    def __init__(
        self,
        x: float,
        height: float,
        gap: int = PIPE_GAP,
        base_speed: float = PIPE_SPEED,
        move_speed: float = 0.0,
    ) -> None:
        self.x = float(x)
        self.height = float(height)
        self.gap = gap
        self.base_speed = base_speed
        self.move_speed = float(move_speed)
        self.move_dir = 1 if move_speed else 0
        self.min_height = 70.0
        self.max_height = float(max(80, PLAYABLE_HEIGHT - gap - 70))
        self.top_rect = pygame.Rect(int(x), 0, PIPE_WIDTH, int(height))
        self.bottom_rect = pygame.Rect(
            int(x), int(height) + gap, PIPE_WIDTH, PLAYABLE_HEIGHT - int(height) - gap
        )
        self.top_cap_rect = pygame.Rect(
            int(x) - 10, int(height) - PIPE_CAP_HEIGHT, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.bottom_cap_rect = pygame.Rect(
            int(x) - 10, int(height) + gap, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.passed = False

    def update(self, speed_multiplier: float = 1.0, dt: float = 1.0 / FPS) -> None:
        """Scroll pipe leftward by speed * dt and apply vertical oscillation."""
        dt = max(0.0, min(MAX_DT, dt))
        scale = dt * FPS
        self.x -= self.base_speed * speed_multiplier * scale
        if self.move_speed > 0.0:
            self.height += self.move_speed * self.move_dir * scale
            if self.height <= self.min_height:
                self.height = self.min_height
                self.move_dir = 1
            elif self.height >= self.max_height:
                self.height = self.max_height
                self.move_dir = -1

        ix = int(self.x)
        ih = int(self.height)
        self.top_rect.x = ix
        self.top_rect.height = ih
        self.bottom_rect.x = ix
        self.bottom_rect.y = ih + self.gap
        self.bottom_rect.height = PLAYABLE_HEIGHT - ih - self.gap
        self.top_cap_rect.x = ix - 10
        self.top_cap_rect.y = ih - PIPE_CAP_HEIGHT
        self.bottom_cap_rect.x = ix - 10
        self.bottom_cap_rect.y = ih + self.gap

    def collides_with(self, hitbox: pygame.Rect) -> bool:
        """Return True if the given rect overlaps either pipe body or cap."""
        return (
            hitbox.colliderect(self.top_rect)
            or hitbox.colliderect(self.bottom_rect)
            or hitbox.colliderect(self.top_cap_rect)
            or hitbox.colliderect(self.bottom_cap_rect)
        )

    def _draw_segment(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        is_cap: bool = False,
        high_contrast: bool = False,
    ) -> None:
        """Draw a single pipe body or cap with cylindrical shading and border."""
        if rect.height <= 0 or rect.width <= 0:
            return
        base_color = (74, 182, 56) if not is_cap else (84, 198, 64)
        highlight = (145, 226, 98)
        shadow = (38, 126, 28)
        border = (255, 255, 255) if high_contrast else (24, 68, 18)

        pygame.draw.rect(screen, base_color, rect)
        # Cylindrical highlight band on left and shadow band on right
        hi_w = max(6, rect.width // 6)
        sh_w = max(8, rect.width // 5)
        pygame.draw.rect(screen, highlight, (rect.x + 6, rect.y, hi_w, rect.height))
        pygame.draw.rect(
            screen, shadow, (rect.right - sh_w - 2, rect.y, sh_w, rect.height)
        )
        pygame.draw.rect(screen, border, rect, 3 if high_contrast else 2)

    def draw(self, screen: pygame.Surface, high_contrast: bool = False) -> None:
        """Render top and bottom pipe bodies and caps."""
        self._draw_segment(screen, self.top_rect, is_cap=False, high_contrast=high_contrast)
        self._draw_segment(screen, self.bottom_rect, is_cap=False, high_contrast=high_contrast)
        self._draw_segment(screen, self.top_cap_rect, is_cap=True, high_contrast=high_contrast)
        self._draw_segment(screen, self.bottom_cap_rect, is_cap=True, high_contrast=high_contrast)

    def is_off_screen(self) -> bool:
        """Return True once the pipe cap has fully scrolled off the left edge."""
        return self.x + PIPE_CAP_WIDTH - 10 < 0


class Ground:
    """Scrolling grass and soil floor synced with pipe speed."""

    def __init__(self, y: int = PLAYABLE_HEIGHT, height: int = GROUND_HEIGHT, tile_width: int = 40) -> None:
        self.y = y
        self.height = height
        self.tile_width = tile_width
        self.offset = 0.0
        self._surface = self._build_tile_surface()

    def _build_tile_surface(self) -> pygame.Surface:
        """Pre-render static repeating ground strip once to avoid per-frame polygons."""
        surf = pygame.Surface((WIDTH + self.tile_width, self.height))
        surf.fill((222, 216, 149))
        pygame.draw.rect(surf, (115, 191, 46), (0, 0, WIDTH + self.tile_width, 14))
        pygame.draw.line(surf, (85, 130, 30), (0, 0), (WIDTH + self.tile_width, 0), 2)
        for x in range(0, WIDTH + self.tile_width * 2, self.tile_width):
            pygame.draw.polygon(
                surf,
                (155, 215, 70),
                [(x, 14), (x + 16, 14), (x + 8, 2), (x - 8, 2)],
            )
        return surf

    def update(self, speed_multiplier: float = 1.0, dt: float = 1.0 / FPS) -> None:
        """Scroll floor stripes leftward at pipe velocity."""
        scale = dt * FPS
        self.offset = (self.offset + PIPE_SPEED * speed_multiplier * scale) % self.tile_width

    def draw(self, screen: pygame.Surface) -> None:
        """Blit the pre-rendered ground strip shifted by scroll offset."""
        screen.blit(self._surface, (-int(self.offset), self.y))


class Coin:
    """Spinning gold coin placed inside pipe gaps for bonus points."""

    def __init__(self, x: float, y: float, radius: int = 11, base_speed: float = PIPE_SPEED) -> None:
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.base_speed = base_speed
        self.spin_phase = 0.0
        self.collected = False
        self.rect = pygame.Rect(int(x - radius), int(y - radius), radius * 2, radius * 2)

    def update(self, speed_multiplier: float = 1.0, dt: float = 1.0 / FPS) -> None:
        """Scroll leftward with pipes and advance spin animation."""
        scale = dt * FPS
        self.x -= self.base_speed * speed_multiplier * scale
        self.spin_phase += dt * 7.0
        self.rect.x = int(self.x - self.radius)
        self.rect.y = int(self.y - self.radius)

    def is_off_screen(self) -> bool:
        return self.x + self.radius < 0

    def draw(self, screen: pygame.Surface) -> None:
        if self.collected:
            return
        width_scale = max(0.28, abs(math.cos(self.spin_phase)))
        rx = max(3, int(self.radius * width_scale))
        ry = self.radius
        ellipse_rect = pygame.Rect(int(self.x - rx), int(self.y - ry), rx * 2, ry * 2)
        pygame.draw.ellipse(screen, (255, 208, 40), ellipse_rect)
        pygame.draw.ellipse(screen, (190, 130, 15), ellipse_rect, 2)
        if rx > 5:
            inner_rect = ellipse_rect.inflate(-6, -6)
            pygame.draw.ellipse(screen, (255, 240, 135), inner_rect, 1)
