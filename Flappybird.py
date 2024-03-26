"""Flappy Bird arcade game."""

import random
import sys

import pygame

from flappybird.audio import SoundManager
from flappybird.config import (
    BLUE,
    FPS,
    GAME_OVER,
    HEIGHT,
    HIGH_SCORE_FILE,
    MAX_DT,
    MENU,
    PAUSED,
    PIPE_GAP,
    PIPE_SPACING,
    PIPE_WIDTH,
    PLAYING,
    RED,
    WHITE,
    WIDTH,
    YELLOW,
)
from flappybird.entities import Bird, Pipe

# Initialize Pygame
pygame.init()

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
        self.audio = SoundManager()
        self.reset_game()

    def play_sound(self, name):
        """Play a named sound effect via SoundManager."""
        self.audio.play(name)

        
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
                if not pipe.passed and pipe.x + PIPE_WIDTH < self.bird.x:
                    pipe.passed = True
                    self.score += 1
                    self.play_sound("score")

            # Increase game speed smoothly every 5 points
            self.game_speed = min(2.0, 1.0 + (self.score // 5) * 0.1)

            # Collision detection
            if self.check_collision():
                self.state = GAME_OVER
                self.play_sound("death")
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
        self.play_sound("flap")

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
                if event.key == pygame.K_m:
                    self.audio.toggle_mute()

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
            dt = min(self.clock.tick(FPS) / 1000.0, MAX_DT)
            running = self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()

# Main game loop
if __name__ == "__main__":
    game = Game()
    game.run()
