"""Flappy Bird arcade game."""

import array
import math
import random
import sys

import pygame

# Initialize Pygame
pygame.init()
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2)
    MIXER_AVAILABLE = True
except pygame.error:
    MIXER_AVAILABLE = False

# Game Constants
WIDTH = 800
HEIGHT = 600
FPS = 60
GRAVITY = 0.6
FLAP_STRENGTH = -12
PIPE_SPEED = 4
PIPE_GAP = 180
PIPE_SPACING = 320  # horizontal pixels between pipes
BIRD_SIZE = 25
HIGH_SCORE_FILE = "high_score.txt"

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (135, 206, 235)
GREEN = (34, 139, 34)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Game States
MENU = 0
PLAYING = 1
GAME_OVER = 2
PAUSED = 3

class Bird:
    """Player-controlled bird with gravity, flapping, and rotation."""

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.velocity = 0.0
        self.rect = pygame.Rect(int(x), int(y), BIRD_SIZE, BIRD_SIZE)
        self.rotation = 0.0
        self.animation_frame = 0.0
        self.animation_speed = 0.2

    @property
    def hitbox(self):
        """Forgiving hitbox inset slightly inside the circular bird sprite."""
        return self.rect.inflate(-6, -6)

    def update(self, dt=1.0 / FPS):
        scale = dt * FPS
        # Apply gravity (frame-rate independent)
        self.velocity += GRAVITY * scale
        self.y += self.velocity * scale

        # Update rectangle position
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        # Update rotation based on velocity
        self.rotation = max(-30, min(90, self.velocity * 3))

        # Update animation frame
        self.animation_frame += self.animation_speed * scale
        
    def flap(self):
        self.velocity = FLAP_STRENGTH
        
    def draw(self, screen):
        # Create bird surface with rotation
        bird_surface = pygame.Surface((BIRD_SIZE, BIRD_SIZE), pygame.SRCALPHA)
        
        # Draw bird body (circle)
        pygame.draw.circle(bird_surface, YELLOW, (BIRD_SIZE//2, BIRD_SIZE//2), BIRD_SIZE//2)
        
        # Draw bird eye
        pygame.draw.circle(bird_surface, BLACK, (BIRD_SIZE//2 + 5, BIRD_SIZE//2 - 5), 3)
        
        # Draw bird wing (animated)
        wing_offset = int(3 * abs(math.sin(self.animation_frame)))
        pygame.draw.ellipse(bird_surface, WHITE, (5, BIRD_SIZE//2 - wing_offset, 8, 6))
        
        # Draw bird beak
        pygame.draw.polygon(bird_surface, RED, [(BIRD_SIZE, BIRD_SIZE//2), (BIRD_SIZE - 8, BIRD_SIZE//2 - 3), (BIRD_SIZE - 8, BIRD_SIZE//2 + 3)])
        
        # Rotate and draw
        rotated_surface = pygame.transform.rotate(bird_surface, self.rotation)
        screen.blit(rotated_surface, (self.x - rotated_surface.get_width()//2 + BIRD_SIZE//2, self.y - rotated_surface.get_height()//2 + BIRD_SIZE//2))

PIPE_WIDTH = 60
PIPE_CAP_WIDTH = 80
PIPE_CAP_HEIGHT = 20


class Pipe:
    """Obstacle pair consisting of top and bottom pipe segments."""

    def __init__(self, x, height):
        self.x = float(x)
        self.height = height
        self.top_rect = pygame.Rect(int(x), 0, PIPE_WIDTH, height)
        self.bottom_rect = pygame.Rect(
            int(x), height + PIPE_GAP, PIPE_WIDTH, HEIGHT - height - PIPE_GAP
        )
        self.top_cap_rect = pygame.Rect(
            int(x) - 10, height - PIPE_CAP_HEIGHT, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.bottom_cap_rect = pygame.Rect(
            int(x) - 10, height + PIPE_GAP, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT
        )
        self.passed = False

    def update(self, speed_multiplier=1.0, dt=1.0 / FPS):
        scale = dt * FPS
        self.x -= PIPE_SPEED * speed_multiplier * scale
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
        # Draw pipe body
        pygame.draw.rect(screen, GREEN, self.top_rect)
        pygame.draw.rect(screen, GREEN, self.bottom_rect)

        # Draw pipe caps
        pygame.draw.rect(screen, (0, 100, 0), self.top_cap_rect)
        pygame.draw.rect(screen, (0, 100, 0), self.bottom_cap_rect)

    def is_off_screen(self):
        return self.x + PIPE_CAP_WIDTH - 10 < 0

class Game:
    """Main game state controller and Pygame render loop."""

    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Flappy Bird - College Project")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 32)
        self.font_small = pygame.font.SysFont("Arial", 24)
        
        self.state = MENU
        self.reset_game()
        self.load_sounds()
        
    def load_sounds(self):
        """Create simple sound effects using pure-Python waveform synthesis."""
        self.flap_sound = self.generate_beep(800, 100)
        self.score_sound = self.generate_beep(1000, 150)
        self.death_sound = self.generate_beep(200, 300)

    def play_sound(self, sound):
        """Play a sound effect safely when audio hardware is available."""
        if sound is not None:
            sound.play()

    def generate_beep(self, frequency, duration):
        """Generate a stereo 16-bit PCM sine wave sound without numpy."""
        if not MIXER_AVAILABLE or not pygame.mixer.get_init():
            return None
        sample_rate = 22050
        samples = int(duration * sample_rate / 1000)
        buf = array.array("h")
        angular = 2.0 * math.pi * frequency / sample_rate
        for i in range(samples):
            val = int(16000 * math.sin(angular * i))
            buf.append(val)
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf)

        
    def reset_game(self):
        self.bird = Bird(100, HEIGHT // 2)
        self.pipes = []
        self.score = 0
        self.high_score = self.load_high_score()
        self.frame_count = 0
        self.game_speed = 1.0
        
    def load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r") as f:
                return int(f.read())
        except (OSError, ValueError):
            return 0
            
    def save_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "w") as f:
                f.write(str(self.high_score))
        except OSError:
            pass
            
    def create_pipe(self):
        height = random.randint(100, HEIGHT - 200)
        return Pipe(WIDTH, height)
        
    def update(self, dt=1.0 / FPS):
        if self.state == PLAYING:
            # Bird update
            self.bird.update(dt)

            # Spawn pipes at consistent horizontal spacing regardless of speed
            if not self.pipes or (WIDTH - self.pipes[-1].x) >= PIPE_SPACING:
                self.pipes.append(self.create_pipe())

            # Update pipes with active speed multiplier
            for pipe in self.pipes[:]:
                pipe.update(self.game_speed, dt)
                if pipe.is_off_screen():
                    self.pipes.remove(pipe)

            # Score update
            for pipe in self.pipes:
                if not pipe.passed and pipe.x + 60 < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    self.play_sound(self.score_sound)

            # Increase game speed smoothly every 5 points
            self.game_speed = min(2.0, 1.0 + (self.score // 5) * 0.1)

            # Collision detection
            if self.check_collision():
                self.state = GAME_OVER
                self.play_sound(self.death_sound)
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()

            self.frame_count += 1
            
    def check_collision(self):
        hitbox = self.bird.hitbox
        # Check wall collision
        if hitbox.top <= 0 or hitbox.bottom >= HEIGHT:
            return True

        # Check pipe collision (bodies and caps)
        for pipe in self.pipes:
            if pipe.collides_with(hitbox):
                return True

        return False
        
    def draw(self):
        # Draw background
        self.screen.fill(BLUE)
        
        # Draw clouds (simple decoration)
        self.draw_clouds()
        
        if self.state == MENU:
            self.draw_menu()
        elif self.state == PLAYING:
            self.draw_game()
        elif self.state == GAME_OVER:
            self.draw_game_over()
        elif self.state == PAUSED:
            self.draw_paused()
            
        pygame.display.flip()
        
    def draw_clouds(self):
        # Simple cloud decoration
        for i in range(3):
            x = (pygame.time.get_ticks() // 50 + i * 300) % (WIDTH + 100)
            y = 50 + i * 30
            pygame.draw.circle(self.screen, WHITE, (x, y), 20)
            pygame.draw.circle(self.screen, WHITE, (x + 20, y), 25)
            pygame.draw.circle(self.screen, WHITE, (x + 40, y), 20)
            
    def draw_menu(self):
        # Title
        title = self.font_large.render("FLAPPY BIRD", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//3))
        self.screen.blit(title, title_rect)
        
        # Instructions
        instructions = [
            "Press SPACE / Click to start",
            "SPACE / W / UP / Click to flap",
            "Press P to pause",
            "Press R to restart",
            "Press ESC to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2 + i * 30))
            self.screen.blit(text, text_rect)
            
        # High score
        if self.high_score > 0:
            high_score_text = self.font_medium.render(f"High Score: {self.high_score}", True, YELLOW)
            high_score_rect = high_score_text.get_rect(center=(WIDTH//2, HEIGHT * 3//4))
            self.screen.blit(high_score_text, high_score_rect)
            
    def draw_game(self):
        # Draw pipes
        for pipe in self.pipes:
            pipe.draw(self.screen)
            
        # Draw bird
        self.bird.draw(self.screen)
        
        # Draw score
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Draw speed indicator
        speed_text = self.font_small.render(f"Speed: {self.game_speed:.1f}x", True, WHITE)
        self.screen.blit(speed_text, (10, 50))
        
    def draw_game_over(self):
        # Game over text
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//3))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.screen.blit(score_text, score_rect)
        
        # High score
        if self.score == self.high_score:
            new_record_text = self.font_medium.render("NEW RECORD!", True, YELLOW)
            new_record_rect = new_record_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
            self.screen.blit(new_record_text, new_record_rect)
        else:
            high_score_text = self.font_medium.render(f"High Score: {self.high_score}", True, YELLOW)
            high_score_rect = high_score_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
            self.screen.blit(high_score_text, high_score_rect)
            
        # Instructions
        restart_text = self.font_small.render("Press R to restart or SPACE for menu", True, WHITE)
        restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT * 3//4))
        self.screen.blit(restart_text, restart_rect)
        
    def draw_paused(self):
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.screen.blit(pause_text, pause_rect)
        
        # Instructions
        resume_text = self.font_small.render("Press P to resume", True, WHITE)
        resume_rect = resume_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
        self.screen.blit(resume_text, resume_rect)
        
    def trigger_flap(self):
        """Make the bird flap and play the flap sound."""
        self.bird.flap()
        self.play_sound(self.flap_sound)

    def handle_events(self):
        flap_keys = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == MENU:
                    self.state = PLAYING
                elif self.state == PLAYING:
                    self.trigger_flap()
                elif self.state == GAME_OVER:
                    self.reset_game()
                    self.state = PLAYING

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if self.state == MENU:
                    if event.key in flap_keys:
                        self.state = PLAYING

                elif self.state == PLAYING:
                    if event.key in flap_keys:
                        self.trigger_flap()
                    elif event.key == pygame.K_p:
                        self.state = PAUSED

                elif self.state == PAUSED:
                    if event.key == pygame.K_p:
                        self.state = PLAYING

                elif self.state == GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = PLAYING
                    elif event.key in flap_keys:
                        self.reset_game()
                        self.state = MENU

        return True
        
    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            running = self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()

# Main game loop
if __name__ == "__main__":
    game = Game()
    game.run()
