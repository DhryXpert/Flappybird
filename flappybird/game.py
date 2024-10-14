"""Main Flappy Bird game loop, state controller, and renderer."""

import os
import random
import sys
import tempfile
import time

import pygame

from flappybird.achievements import (
    ACHIEVEMENTS,
    AchievementToast,
    draw_medal,
    evaluate_achievements,
    get_medal,
)
from flappybird.audio import SoundManager
from flappybird.autopilot import AutopilotController
from flappybird.background import CloudLayer, ParallaxSkyline, SkyCycle
from flappybird.cli import parse_args
from flappybird.logging_utils import configure_logging, load_font
from flappybird.config import (
    BIRD_SKINS,
    DIFFICULTIES,
    FLAP_KEY_MAP,
    FPS,
    GAME_OVER,
    GET_READY,
    HEIGHT,
    MAX_DT,
    MENU,
    PAUSED,
    PIPE_WIDTH,
    PLAYABLE_HEIGHT,
    PLAYING,
    RED,
    SAVE_DATA_FILE,
    SETTINGS,
    SKINS,
    STATS,
    WHITE,
    WIDTH,
    YELLOW,
)
from flappybird.entities import Bird, Coin, Ground, Pipe
from flappybird.particles import ParticleSystem, ScorePopup
from flappybird.powerups import (
    POWERUP_MINI,
    POWERUP_SLOWMO,
    PowerUpManager,
)
from flappybird.storage import SaveStorage
from flappybird.ui import ButtonGroup, UIButton


class Game:
    """Main game state controller and Pygame render loop."""

    def __init__(
        self,
        muted=None,
        difficulty=None,
        save_path=SAVE_DATA_FILE,
        seed=None,
        autopilot=False,
        practice_mode=False,
        fps=FPS,
        skin=None,
    ):
        if not pygame.get_init():
            pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self._flash_surface = pygame.Surface((WIDTH, HEIGHT))
        self._flash_surface.fill((255, 255, 255))
        self._dim_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._dim_surface.fill((12, 16, 26, 130))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.target_fps = max(15, min(240, int(fps)))
        self.logger = configure_logging(debug=False)
        self.font_large = load_font("Arial", 48, bold=True)
        self.font_medium = load_font("Arial", 32)
        self.font_small = load_font("Arial", 24)

        self.seed = seed
        self.rng = random.Random(seed)
        self.practice_mode = bool(practice_mode)
        self.autopilot = bool(autopilot)
        self.show_telemetry = False
        self.last_dt = 1.0 / FPS
        self.autopilot_ai = AutopilotController()
        self.storage = SaveStorage(path=save_path)
        if skin and skin in self.storage.data.get("unlocked_skins", []):
            self.storage.data["selected_skin"] = skin
        settings = self.storage.data["settings"]
        chosen_diff = difficulty or settings.get("difficulty", "normal")
        self.difficulty = chosen_diff if chosen_diff in DIFFICULTIES else "normal"
        effective_muted = settings.get("muted", False) if muted is None else muted
        self.state = MENU
        self.audio = SoundManager(
            muted=effective_muted, volume=settings.get("volume", 0.7)
        )
        self.sky = SkyCycle()
        self.clouds = CloudLayer()
        self.skyline = ParallaxSkyline()
        self.particles = ParticleSystem()
        self.powerups = PowerUpManager()
        self.popups = []
        self.menu_buttons = self._build_menu_buttons()
        self.skin_buttons = self._build_skin_buttons()
        self.settings_buttons = self._build_settings_buttons()
        self.pause_buttons = self._build_pause_buttons()
        self.stats_buttons = ButtonGroup(
            [
                UIButton(
                    (WIDTH // 2 - 110, PLAYABLE_HEIGHT - 64, 220, 42),
                    "Back to Menu",
                    lambda: self._open_state(MENU),
                    bg_color=(85, 58, 62),
                    hover_color=(128, 78, 84),
                )
            ]
        )
        self.toasts = []
        self.skin_notice = ""
        self.preview_bird = Bird(WIDTH // 2 - 16, 132, size=32)
        self.reset_game()

    def _build_menu_buttons(self):
        """Construct interactive Main Menu buttons."""
        bw, bh = 230, 42
        bx = WIDTH // 2 - bw // 2
        start_y = 225
        gap = 52
        return ButtonGroup(
            [
                UIButton(
                    (bx, start_y, bw, bh),
                    "Play Game",
                    lambda: self._start_run(),
                    bg_color=(46, 148, 72),
                    hover_color=(64, 184, 94),
                ),
                UIButton(
                    (bx, start_y + gap, bw, bh),
                    f"Mode: {self.diff_cfg['label']}",
                    lambda: self._on_menu_cycle_difficulty(),
                ),
                UIButton(
                    (bx, start_y + gap * 2, bw, bh),
                    "Bird Skins",
                    lambda: self._open_state(SKINS),
                ),
                UIButton(
                    (bx, start_y + gap * 3, bw, bh),
                    "Stats & Medals",
                    lambda: self._open_state(STATS),
                ),
                UIButton(
                    (bx, start_y + gap * 4, bw, bh),
                    "Settings",
                    lambda: self._open_state(SETTINGS),
                ),
            ]
        )

    def _build_skin_buttons(self):
        """Construct interactive Skin Shop buttons."""
        buttons = []
        bw, bh = 320, 40
        bx = WIDTH // 2 - bw // 2
        start_y = 200
        unlocked = self.storage.data["unlocked_skins"]
        selected = self.storage.data["selected_skin"]
        for i, (skin_id, spec) in enumerate(BIRD_SKINS.items()):
            if skin_id == selected:
                suffix = " [EQUIPPED]"
            elif skin_id in unlocked:
                suffix = " [OWNED]"
            else:
                suffix = f" ({spec['cost']} Coins)"
            buttons.append(
                UIButton(
                    (bx, start_y + i * 48, bw, bh),
                    f"{spec['name']}{suffix}",
                    lambda sid=skin_id: self._select_skin(sid),
                )
            )
        buttons.append(
            UIButton(
                (bx, start_y + len(BIRD_SKINS) * 48 + 8, bw, bh),
                "Back to Menu",
                lambda: self._open_state(MENU),
                bg_color=(85, 58, 62),
                hover_color=(128, 78, 84),
            )
        )
        return ButtonGroup(buttons)

    def _select_skin(self, skin_id):
        ok, msg = self.storage.unlock_or_select_skin(skin_id)
        self.audio.play("coin" if ok else "click")
        self.skin_notice = f"{BIRD_SKINS[skin_id]['name']}: {msg}"
        self.preview_bird.skin_id = self.storage.data["selected_skin"]
        self.bird.skin_id = self.storage.data["selected_skin"]
        self.skin_buttons = self._build_skin_buttons()

    def _start_run(self):
        self.audio.play("click")
        self.reset_game()
        self.state = GET_READY

    def _on_menu_cycle_difficulty(self):
        self.audio.play("click")
        self.cycle_difficulty()

    def _build_settings_buttons(self):
        """Construct interactive Settings buttons."""
        bw, bh = 320, 40
        bx = WIDTH // 2 - bw // 2
        start_y = 118
        s = self.storage.data["settings"]
        sound_lbl = "Sound: MUTED" if self.audio.muted else "Sound: ON"
        vol_lbl = f"Volume: {int(round(self.audio.volume * 100))}%"
        fx_lbl = f"Visual Effects: {'ON' if s.get('effects', True) else 'OFF'}"
        hb_lbl = f"Hitbox Overlay (H): {'ON' if s.get('show_hitboxes', False) else 'OFF'}"
        pr_lbl = f"Practice Mode (C): {'ON' if self.practice_mode else 'OFF'}"
        fk_id = s.get("flap_key", "all")
        fk_lbl = f"Flap Key: {FLAP_KEY_MAP.get(fk_id, FLAP_KEY_MAP['all'])[0]}"
        hc_lbl = f"High Contrast (K): {'ON' if s.get('high_contrast', False) else 'OFF'}"
        return ButtonGroup(
            [
                UIButton(
                    (bx, start_y, bw, bh),
                    f"Difficulty: {self.diff_cfg['label']}",
                    lambda: self._settings_cycle_difficulty(),
                ),
                UIButton(
                    (bx, start_y + 42, bw, bh),
                    sound_lbl,
                    lambda: self._settings_toggle_mute(),
                ),
                UIButton(
                    (bx, start_y + 84, bw, bh),
                    vol_lbl,
                    lambda: self._settings_cycle_volume(),
                ),
                UIButton(
                    (bx, start_y + 126, bw, bh),
                    fx_lbl,
                    lambda: self._settings_toggle_bool("effects"),
                ),
                UIButton(
                    (bx, start_y + 168, bw, bh),
                    hb_lbl,
                    lambda: self._settings_toggle_bool("show_hitboxes"),
                ),
                UIButton(
                    (bx, start_y + 210, bw, bh),
                    pr_lbl,
                    lambda: self.toggle_practice_mode(),
                ),
                UIButton(
                    (bx, start_y + 252, bw, bh),
                    fk_lbl,
                    lambda: self.cycle_flap_key(),
                ),
                UIButton(
                    (bx, start_y + 294, bw, bh),
                    hc_lbl,
                    lambda: self._settings_toggle_bool("high_contrast"),
                ),
                UIButton(
                    (bx, start_y + 340, bw, bh),
                    "Back to Menu",
                    lambda: self._open_state(MENU),
                    bg_color=(85, 58, 62),
                    hover_color=(128, 78, 84),
                ),
            ]
        )

    def cycle_flap_key(self):
        """Cycle through configurable flap key presets and persist."""
        keys = list(FLAP_KEY_MAP.keys())
        cur = self.storage.data["settings"].get("flap_key", "all")
        if cur not in keys:
            cur = "all"
        nxt = keys[(keys.index(cur) + 1) % len(keys)]
        self.storage.data["settings"]["flap_key"] = nxt
        self.storage.save()
        self.audio.play("click")
        self.settings_buttons = self._build_settings_buttons()
        return nxt

    def get_flap_keys(self):
        """Return tuple of pygame keycodes currently bound to Flap."""
        cur = self.storage.data["settings"].get("flap_key", "all")
        return FLAP_KEY_MAP.get(cur, FLAP_KEY_MAP["all"])[1]

    def toggle_practice_mode(self):
        """Toggle non-lethal Practice / Chill mode."""
        self.practice_mode = not self.practice_mode
        self.audio.play("click")
        self.settings_buttons = self._build_settings_buttons()
        return self.practice_mode

    def _settings_cycle_difficulty(self):
        self.audio.play("click")
        self.cycle_difficulty()
        self.settings_buttons = self._build_settings_buttons()

    def _settings_toggle_mute(self):
        muted = self.audio.toggle_mute()
        self.storage.data["settings"]["muted"] = muted
        self.storage.save()
        self.audio.play("click")
        self.settings_buttons = self._build_settings_buttons()

    def _settings_cycle_volume(self):
        steps = [0.25, 0.5, 0.75, 1.0]
        cur = self.audio.volume
        nxt = next((v for v in steps if v > cur + 0.05), steps[0])
        self.audio.set_volume(nxt)
        self.storage.data["settings"]["volume"] = nxt
        self.storage.save()
        self.audio.play("click")
        self.settings_buttons = self._build_settings_buttons()

    def _settings_toggle_bool(self, key):
        s = self.storage.data["settings"]
        s[key] = not s.get(key, False)
        self.storage.save()
        self.audio.play("click")
        self.settings_buttons = self._build_settings_buttons()

    def _build_pause_buttons(self):
        """Construct interactive Pause overlay buttons."""
        bw, bh = 220, 42
        bx = WIDTH // 2 - bw // 2
        return ButtonGroup(
            [
                UIButton(
                    (bx, 250, bw, bh),
                    "Resume",
                    lambda: self._begin_resume_countdown(),
                    bg_color=(46, 148, 72),
                    hover_color=(64, 184, 94),
                ),
                UIButton(
                    (bx, 304, bw, bh),
                    "Restart",
                    lambda: self._start_run(),
                ),
                UIButton(
                    (bx, 358, bw, bh),
                    "Main Menu",
                    lambda: self._open_state(MENU),
                    bg_color=(85, 58, 62),
                    hover_color=(128, 78, 84),
                ),
            ]
        )

    def _begin_resume_countdown(self):
        self.audio.play("click")
        self.resume_countdown = 2.4
        self.state = PLAYING

    def _open_state(self, state):
        self.audio.play("click")
        if state == SKINS:
            self.skin_notice = ""
            self.preview_bird.skin_id = self.storage.data["selected_skin"]
            self.skin_buttons = self._build_skin_buttons()
        elif state == SETTINGS:
            self.settings_buttons = self._build_settings_buttons()
        self.state = state

    @property
    def diff_cfg(self):
        """Return active difficulty configuration dictionary."""
        return DIFFICULTIES[self.difficulty]

    def set_difficulty(self, difficulty):
        """Select a difficulty preset ('easy', 'normal', or 'hard')."""
        if difficulty in DIFFICULTIES:
            self.difficulty = difficulty
            self.storage.data["settings"]["difficulty"] = difficulty
            self.storage.save()
            if hasattr(self, "menu_buttons") and len(self.menu_buttons.buttons) > 1:
                self.menu_buttons.buttons[1].label = f"Mode: {self.diff_cfg['label']}"
            self.reset_game()

    def cycle_difficulty(self):
        """Cycle through easy -> normal -> hard."""
        keys = list(DIFFICULTIES.keys())
        next_idx = (keys.index(self.difficulty) + 1) % len(keys)
        self.set_difficulty(keys[next_idx])

    def play_sound(self, name):
        """Play a named sound effect via SoundManager."""
        self.audio.play(name)

    def reset_game(self):
        """Reset per-run gameplay entities and counters."""
        self.rng = random.Random(self.seed)
        cfg = self.diff_cfg
        self.bird = Bird(
            100,
            PLAYABLE_HEIGHT // 2,
            gravity=cfg["gravity"],
            flap_strength=cfg["flap_strength"],
            skin_id=self.storage.data.get("selected_skin", "classic"),
        )
        self.pipes = []
        self.coins = []
        self.ground = Ground()
        self.particles.clear()
        self.powerups.reset()
        self.popups.clear()
        self.score = 0
        self.pipes_passed = 0
        self.run_coins = 0
        self.shields_used = 0
        self.is_new_record = False
        self.newly_unlocked = []
        self.high_score = self.load_high_score()
        self.frame_count = 0
        self.game_speed = 1.0
        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.score_pop_timer = 0.0
        self.invuln_timer = 0.0
        self.resume_countdown = 0.0
        self.game_over_timer = 0.0
        self.autopilot_ai.reset()

    def load_high_score(self):
        """Read saved high score for the active difficulty."""
        return self.storage.get_high_score(self.difficulty)

    def _bounce_off_collision(self, label, color, invuln_secs=1.2):
        """Recover from a collision safely (shared by Shield and Practice mode)."""
        self.invuln_timer = invuln_secs
        self.shake_timer = 0.14
        if self.bird.hitbox.bottom >= PLAYABLE_HEIGHT:
            self.bird.y = float(PLAYABLE_HEIGHT - self.bird.size - 8)
            self.bird.velocity = self.diff_cfg["flap_strength"] * 0.75
        elif self.bird.hitbox.top <= 0:
            self.bird.y = 8.0
            self.bird.velocity = 2.0
        self.bird.rect.x = int(self.bird.x)
        self.bird.rect.y = int(self.bird.y)
        self.particles.emit_burst(
            self.bird.x + self.bird.size // 2,
            self.bird.y + self.bird.size // 2,
            color=color,
            count=14,
        )
        self.popups.append(ScorePopup(self.bird.x, self.bird.y - 16, label, color))
        self.play_sound("shield_break")

    def save_high_score(self):
        """Persist current progression, high score, and newly earned achievements."""
        if self.practice_mode or self.autopilot:
            return
        self.is_new_record = self.storage.record_run(
            self.difficulty,
            self.score,
            self.pipes_passed,
            self.run_coins,
            self.shields_used,
        )
        self.newly_unlocked = evaluate_achievements(
            self.storage.data,
            {
                "score": self.score,
                "pipes_passed": self.pipes_passed,
                "difficulty": self.difficulty,
            },
        )
        if self.newly_unlocked:
            for ach in self.newly_unlocked:
                self.toasts.append(AchievementToast(ach["title"], ach["desc"]))
            self.storage.save()
        self.high_score = self.storage.get_high_score(self.difficulty)

    def create_pipe(self):
        """Create a new Pipe at the right screen edge with a random gap height."""
        cfg = self.diff_cfg
        gap = cfg["pipe_gap"]
        max_top = max(120, PLAYABLE_HEIGHT - gap - 80)
        height = self.rng.randint(80, max_top)
        move_speed = 0.0
        if self.score >= 8 and self.rng.random() < min(0.65, 0.25 + (self.score - 8) * 0.02):
            move_speed = self.rng.uniform(0.6, 1.35)
        return Pipe(WIDTH, height, gap=gap, base_speed=cfg["pipe_speed"], move_speed=move_speed)

    def update(self, dt=1.0 / FPS):
        """Advance gameplay physics, pipe scrolling, score, and collisions."""
        dt = max(0.0, min(MAX_DT, float(dt)))
        self.last_dt = dt
        if self.state == MENU:
            self.sky.update(dt)
            self.clouds.update(dt, 1.0)
            self.skyline.update(dt, 1.0)
            self.ground.update(1.0, dt)
        elif self.state == SKINS:
            self.sky.update(dt)
            self.clouds.update(dt, 1.0)
            self.skyline.update(dt, 1.0)
            self.ground.update(1.0, dt)
            self.preview_bird.hover(dt)
        elif self.state == SETTINGS:
            self.sky.update(dt)
            self.clouds.update(dt, 1.0)
            self.skyline.update(dt, 1.0)
            self.ground.update(1.0, dt)
        elif self.state == STATS:
            self.sky.update(dt)
            self.clouds.update(dt, 1.0)
            self.skyline.update(dt, 1.0)
            self.ground.update(1.0, dt)
        elif self.state == GET_READY:
            self.bird.hover(dt)
            self.sky.update(dt)
            self.clouds.update(dt, 1.0)
            self.skyline.update(dt, 1.0)
            self.ground.update(1.0, dt)
        elif self.state == PLAYING:
            if self.resume_countdown > 0.0:
                self.resume_countdown = max(0.0, self.resume_countdown - dt)
                return
            if self.autopilot and self.autopilot_ai.should_flap(self.bird, self.pipes, dt):
                self.trigger_flap()
            self.bird.update(dt)
            self.particles.update(dt)
            self.score_pop_timer = max(0.0, self.score_pop_timer - dt)
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
            for popup in self.popups:
                popup.update(dt)
            self.popups = [p for p in self.popups if p.alive]
            self.sky.update(dt)
            self.clouds.update(dt, self.game_speed)
            self.skyline.update(dt, self.game_speed)
            self.ground.update(self.game_speed, dt)

            if not self.pipes or (WIDTH - self.pipes[-1].x) >= self.diff_cfg["pipe_spacing"]:
                pipe = self.create_pipe()
                self.pipes.append(pipe)
                gap_center_y = pipe.height + pipe.gap // 2
                if self.rng.random() < 0.45:
                    coin_x = pipe.x + PIPE_WIDTH // 2
                    self.coins.append(
                        Coin(coin_x, gap_center_y, base_speed=self.diff_cfg["pipe_speed"])
                    )
                else:
                    self.powerups.maybe_spawn(
                        pipe.x + PIPE_WIDTH // 2,
                        gap_center_y,
                        base_speed=self.diff_cfg["pipe_speed"],
                        rng=self.rng,
                    )

            for pipe in self.pipes[:]:
                pipe.update(self.game_speed, dt)
                if pipe.is_off_screen():
                    self.pipes.remove(pipe)

            for picked in self.powerups.update(self.game_speed, dt, self.bird.hitbox):
                self.particles.emit_burst(
                    picked.x, picked.y, color=picked.spec["color"], count=12
                )
                self.popups.append(
                    ScorePopup(
                        picked.x - 16,
                        picked.y - 16,
                        picked.spec["label"].upper(),
                        picked.spec["color"],
                    )
                )
                self.play_sound("powerup")

            for coin in self.coins[:]:
                coin.update(self.game_speed, dt)
                if not coin.collected and self.bird.hitbox.colliderect(coin.rect):
                    coin.collected = True
                    self.run_coins += 1
                    self.score += 2
                    self.score_pop_timer = 0.18
                    self.particles.emit_burst(coin.x, coin.y, color=(255, 220, 60), count=10)
                    self.popups.append(
                        ScorePopup(coin.x - 8, coin.y - 14, "+2", (255, 220, 60))
                    )
                    self.play_sound("coin")
                if coin.collected or coin.is_off_screen():
                    self.coins.remove(coin)

            for pipe in self.pipes:
                if not pipe.passed and pipe.x + PIPE_WIDTH < self.bird.x:
                    pipe.passed = True
                    self.pipes_passed += 1
                    self.score += 1
                    self.score_pop_timer = 0.18
                    self.popups.append(
                        ScorePopup(self.bird.x + 10, self.bird.y - 12, "+1", YELLOW)
                    )
                    if self.score > 0 and self.score % 10 == 0:
                        self.play_sound("milestone")
                    else:
                        self.play_sound("score")

            cfg = self.diff_cfg
            base_mult = min(
                cfg["max_speed"], 1.0 + (self.score // 5) * cfg["speed_ramp"]
            )
            self.game_speed = base_mult * (
                0.6 if self.powerups.is_active(POWERUP_SLOWMO) else 1.0
            )
            self.bird.set_scale(0.65 if self.powerups.is_active(POWERUP_MINI) else 1.0)

            if self.invuln_timer <= 0.0 and self.check_collision():
                if self.powerups.has_shield:
                    self.powerups.has_shield = False
                    self.shields_used += 1
                    self._bounce_off_collision("SHIELD!", (72, 202, 248), invuln_secs=1.2)
                elif self.practice_mode:
                    self._bounce_off_collision("BOUNCE!", (140, 240, 175), invuln_secs=0.85)
                else:
                    self.bird.alive = False
                    self.state = GAME_OVER
                    self.game_over_timer = 0.0
                    self.shake_timer = 0.25
                    self.flash_alpha = 190.0
                    self.particles.emit_burst(
                        self.bird.x + self.bird.size // 2,
                        self.bird.y + self.bird.size // 2,
                        color=(255, 220, 80),
                        count=22,
                    )
                    self.play_sound("death")
                    self.save_high_score()

            self.frame_count += 1
        elif self.state == GAME_OVER:
            self.game_over_timer = min(0.35, self.game_over_timer + dt)
            self.particles.update(dt)
            self.shake_timer = max(0.0, self.shake_timer - dt)
            self.flash_alpha = max(0.0, self.flash_alpha - dt * 520.0)
        for toast in self.toasts:
            toast.update(dt)
        self.toasts = [t for t in self.toasts if t.alive]

    def check_collision(self):
        """Return True if the bird hits screen boundaries, ground, or any pipe."""
        hitbox = self.bird.hitbox
        if hitbox.top <= 0 or hitbox.bottom >= PLAYABLE_HEIGHT:
            return True

        for pipe in self.pipes:
            if pipe.collides_with(hitbox):
                return True

        return False

    def draw(self):
        """Render the current frame according to the active game state."""
        target = self.canvas
        night_factor = self.sky.draw(target, self.score)
        self.clouds.draw(target)
        self.skyline.draw(target, night_factor)

        if self.state == MENU:
            self.ground.draw(target)
            self.draw_menu(target)
        elif self.state == GET_READY:
            self.bird.draw(target)
            self.ground.draw(target)
            self.draw_get_ready(target)
        elif self.state == PLAYING:
            self.draw_game(target)
            self.ground.draw(target)
        elif self.state == GAME_OVER:
            for pipe in self.pipes:
                pipe.draw(target)
            self.particles.draw(target)
            self.bird.draw(target)
            self.ground.draw(target)
            self.draw_game_over(target)
        elif self.state == PAUSED:
            self.draw_game(target)
            self.ground.draw(target)
            self.draw_paused(target)
        elif self.state == SKINS:
            self.ground.draw(target)
            self.draw_skins(target)
        elif self.state == SETTINGS:
            self.ground.draw(target)
            self.draw_settings(target)
        elif self.state == STATS:
            self.ground.draw(target)
            self.draw_stats(target)
        else:
            self.ground.draw(target)
            self.draw_text(
                target, self.font_medium, "Press ESC to return", WHITE, center=(WIDTH // 2, HEIGHT // 2)
            )

        if self.flash_alpha > 0.0 and self.storage.data["settings"].get("effects", True):
            self._flash_surface.set_alpha(int(self.flash_alpha))
            target.blit(self._flash_surface, (0, 0))

        if self.toasts:
            self.toasts[0].draw(target, self.font_small, width=WIDTH)

        if self.show_telemetry:
            self.draw_telemetry(target)

        ox, oy = 0, 0
        if self.shake_timer > 0.0:
            mag = int(8 * (self.shake_timer / 0.25))
            if mag > 0:
                ox = random.randint(-mag, mag)
                oy = random.randint(-mag, mag)

        win_w, win_h = self.screen.get_size()
        vx, vy, vw, vh = self.get_viewport_rect(win_w, win_h)
        self.screen.fill((0, 0, 0))
        if (vw, vh) == (WIDTH, HEIGHT):
            self.screen.blit(target, (vx + ox, vy + oy))
        else:
            scaled = pygame.transform.smoothscale(target, (vw, vh))
            sx = int(ox * (vw / WIDTH))
            sy = int(oy * (vh / HEIGHT))
            self.screen.blit(scaled, (vx + sx, vy + sy))

        pygame.display.flip()

    @staticmethod
    def get_viewport_rect(win_w, win_h):
        """Return aspect-preserving (x, y, w, h) viewport inside window dimensions."""
        win_w = max(1, int(win_w))
        win_h = max(1, int(win_h))
        scale = min(win_w / WIDTH, win_h / HEIGHT)
        vw = max(1, int(WIDTH * scale))
        vh = max(1, int(HEIGHT * scale))
        vx = (win_w - vw) // 2
        vy = (win_h - vh) // 2
        return vx, vy, vw, vh

    def screen_to_canvas(self, pos):
        """Map window mouse coordinates into virtual 800x600 canvas coordinates."""
        win_w, win_h = self.screen.get_size()
        vx, vy, vw, vh = self.get_viewport_rect(win_w, win_h)
        cx = int((pos[0] - vx) * (WIDTH / vw))
        cy = int((pos[1] - vy) * (HEIGHT / vh))
        return cx, cy

    def draw_telemetry(self, surface):
        """Render developer performance & entity telemetry overlay (F3)."""
        fps = self.clock.get_fps()
        lines = [
            f"FPS: {fps:5.1f}  dt: {self.last_dt * 1000:4.1f}ms",
            f"Bird: ({self.bird.x:.0f}, {self.bird.y:.0f}) vy={self.bird.velocity:+.2f}",
            f"Entities: pipes={len(self.pipes)} coins={len(self.coins)} pt={len(self.particles.particles)}",
        ]
        box = pygame.Rect(WIDTH - 315, PLAYABLE_HEIGHT - 84, 305, 76)
        panel = pygame.Surface((box.width, box.height), pygame.SRCALPHA)
        panel.fill((14, 18, 28, 175))
        surface.blit(panel, box.topleft)
        for i, line in enumerate(lines):
            txt = self.font_small.render(line, True, (150, 240, 170))
            surface.blit(txt, (box.x + 8, box.y + 4 + i * 22))

    def draw_text(self, surface, font, text, color, center=None, topleft=None, scale=1.0):
        """Render crisp text with a dark drop shadow."""
        shadow_surf = font.render(text, True, (20, 24, 30))
        text_surf = font.render(text, True, color)
        if abs(scale - 1.0) > 0.01:
            w = max(1, int(text_surf.get_width() * scale))
            h = max(1, int(text_surf.get_height() * scale))
            shadow_surf = pygame.transform.smoothscale(shadow_surf, (w, h))
            text_surf = pygame.transform.smoothscale(text_surf, (w, h))
        if center is not None:
            rect = text_surf.get_rect(center=center)
        else:
            rect = text_surf.get_rect(topleft=topleft or (0, 0))
        surface.blit(shadow_surf, (rect.x + 2, rect.y + 2))
        surface.blit(text_surf, rect.topleft)

    def draw_menu(self, surface=None):
        """Render main menu title, interactive buttons, coins, and high score."""
        surface = surface or self.screen
        self.draw_text(
            surface, self.font_large, "FLAPPY BIRD", WHITE, center=(WIDTH // 2, 120)
        )
        self.draw_text(
            surface,
            self.font_small,
            f"Best ({self.diff_cfg['label']}): {self.high_score}   |   Coins: {self.storage.data['coins']}",
            YELLOW,
            center=(WIDTH // 2, 175),
        )
        self.menu_buttons.draw(surface, self.font_small)
        self.draw_text(
            surface,
            self.font_small,
            "Arrow Keys / Mouse to select  •  M: Mute  •  ESC: Quit",
            WHITE,
            center=(WIDTH // 2, PLAYABLE_HEIGHT - 26),
        )

    def draw_game(self, surface=None):
        """Render pipes, bird, particles, and active HUD counters."""
        surface = surface or self.screen
        hc = self.storage.data["settings"].get("high_contrast", False)
        for pipe in self.pipes:
            pipe.draw(surface, high_contrast=hc)
        for coin in self.coins:
            coin.draw(surface)
        self.powerups.draw_pickups(surface, self.font_small, high_contrast=hc)

        if self.storage.data["settings"].get("effects", True):
            self.particles.draw(surface)
        if self.invuln_timer <= 0.0 or int(self.invuln_timer * 15) % 2 == 0:
            self.bird.draw(surface)
        if self.storage.data["settings"].get("show_hitboxes", False):
            pygame.draw.rect(surface, (255, 60, 60), self.bird.hitbox, 1)
            for pipe in self.pipes:
                pygame.draw.rect(surface, (255, 220, 40), pipe.top_rect, 1)
                pygame.draw.rect(surface, (255, 220, 40), pipe.bottom_rect, 1)
        if self.powerups.has_shield:
            center = (
                int(self.bird.x + self.bird.size // 2),
                int(self.bird.y + self.bird.size // 2),
            )
            pygame.draw.circle(surface, (72, 202, 248), center, self.bird.size // 2 + 7, 2)
        for popup in self.popups:
            popup.draw(surface, self.font_small)

        pop_scale = 1.0 + 0.25 * (self.score_pop_timer / 0.18) if self.score_pop_timer > 0 else 1.0
        self.draw_text(
            surface,
            self.font_large,
            str(self.score),
            WHITE,
            center=(WIDTH // 2, 48),
            scale=pop_scale,
        )
        self.draw_text(
            surface,
            self.font_small,
            f"Speed: {self.game_speed:.1f}x",
            WHITE,
            topleft=(12, 12),
        )
        self.draw_text(
            surface,
            self.font_small,
            f"Coins: {self.run_coins}",
            YELLOW,
            topleft=(12, 40),
        )
        self.powerups.draw_hud(surface, self.font_small, x=12, y=72)
        if self.practice_mode:
            self.draw_text(
                surface, self.font_small, "PRACTICE", (140, 240, 175), topleft=(WIDTH - 120, 12)
            )
        if self.autopilot:
            self.draw_text(
                surface,
                self.font_small,
                "AUTOPILOT (A)",
                (72, 202, 248),
                topleft=(WIDTH - 165, 38 if self.practice_mode else 12),
            )
        if self.resume_countdown > 0.0:
            count_val = max(1, min(3, int(self.resume_countdown / 0.8) + 1))
            frac = (self.resume_countdown % 0.8) / 0.8
            self.draw_text(
                surface,
                self.font_large,
                str(count_val),
                YELLOW,
                center=(WIDTH // 2, HEIGHT // 2),
                scale=1.1 + 0.45 * frac,
            )

    def draw_game_over(self, surface=None):
        """Render Game Over summary card, earned medal, and restart instructions."""
        surface = surface or self.screen
        progress = min(1.0, self.game_over_timer / 0.35) if self.game_over_timer > 0 else 1.0
        ease = 1.0 - (1.0 - progress) ** 2
        slide_offset = int((1.0 - ease) * 55)
        self.draw_text(
            surface, self.font_large, "GAME OVER", RED, center=(WIDTH // 2, 145)
        )
        card = pygame.Rect(WIDTH // 2 - 190, 195 + slide_offset, 380, 175)
        pygame.draw.rect(surface, (34, 44, 62), card, border_radius=12)
        pygame.draw.rect(surface, (215, 225, 240), card, 2, border_radius=12)

        medal = get_medal(self.score)
        draw_medal(surface, medal, (card.x + 76, card.y + 88), self.font_medium)
        medal_label = f"{medal['name']} Medal" if medal else "No Medal"
        self.draw_text(
            surface, self.font_small, medal_label, YELLOW, center=(card.x + 76, card.y + 142)
        )

        self.draw_text(
            surface,
            self.font_medium,
            f"Score: {self.score}",
            WHITE,
            topleft=(card.x + 150, card.y + 38),
        )
        record_label = (
            "NEW RECORD!"
            if (self.is_new_record and self.score > 0)
            else f"Best: {self.high_score}"
        )
        self.draw_text(
            surface,
            self.font_medium,
            record_label,
            YELLOW,
            topleft=(card.x + 150, card.y + 82),
        )
        self.draw_text(
            surface,
            self.font_small,
            f"Coins: +{self.run_coins}  ({self.diff_cfg['label']})",
            (195, 225, 245),
            topleft=(card.x + 150, card.y + 126),
        )
        self.draw_text(
            surface,
            self.font_small,
            "Press R to restart  •  SPACE for menu",
            WHITE,
            center=(WIDTH // 2, 418),
        )

    def draw_get_ready(self, surface=None):
        """Render Get Ready hover prompt before pipes start spawning."""
        surface = surface or self.screen
        self.draw_text(
            surface, self.font_large, "GET READY!", WHITE, center=(WIDTH // 2, HEIGHT // 3)
        )
        self.draw_text(
            surface,
            self.font_small,
            "Press SPACE or Click to Flap",
            YELLOW,
            center=(WIDTH // 2, HEIGHT // 2 + 40),
        )

    def draw_skins(self, surface=None):
        """Render Skin Shop / Wardrobe overlay with live preview bird."""
        surface = surface or self.screen
        surface.blit(self._dim_surface, (0, 0))
        self.draw_text(surface, self.font_large, "BIRD SKINS", WHITE, center=(WIDTH // 2, 56))
        self.draw_text(
            surface,
            self.font_small,
            f"Coins: {self.storage.data['coins']}",
            YELLOW,
            center=(WIDTH // 2, 96),
        )
        self.preview_bird.draw(surface)
        self.skin_buttons.draw(surface, self.font_small)
        if self.skin_notice:
            self.draw_text(
                surface, self.font_small, self.skin_notice, YELLOW, center=(WIDTH // 2, PLAYABLE_HEIGHT - 24)
            )

    def draw_settings(self, surface=None):
        """Render interactive Settings menu."""
        surface = surface or self.screen
        surface.blit(self._dim_surface, (0, 0))
        self.draw_text(surface, self.font_large, "SETTINGS", WHITE, center=(WIDTH // 2, 66))
        self.settings_buttons.draw(surface, self.font_small)

    def draw_stats(self, surface=None):
        """Render Lifetime Stats, per-mode high scores, and unlocked badges."""
        surface = surface or self.screen
        self.draw_text(surface, self.font_large, "STATS & MEDALS", WHITE, center=(WIDTH // 2, 56))
        panel = pygame.Rect(70, 96, WIDTH - 140, 355)
        pygame.draw.rect(surface, (28, 36, 52), panel, border_radius=12)
        pygame.draw.rect(surface, (195, 210, 230), panel, 2, border_radius=12)

        hs = self.storage.data["high_scores"]
        st = self.storage.data["stats"]
        left_lines = [
            f"Easy Best: {hs.get('easy', 0)}",
            f"Normal Best: {hs.get('normal', 0)}",
            f"Hard Best: {hs.get('hard', 0)}",
            f"Games Played: {st.get('games_played', 0)}",
            f"Total Pipes: {st.get('pipes_passed', 0)}",
            f"Total Coins: {st.get('coins_collected', 0)}",
            f"Best Streak: {st.get('best_streak', 0)}",
        ]
        for i, line in enumerate(left_lines):
            self.draw_text(
                surface, self.font_small, line, WHITE, topleft=(panel.x + 24, panel.y + 22 + i * 40)
            )

        unlocked = set(self.storage.data.get("achievements", []))
        self.draw_text(
            surface,
            self.font_small,
            f"Achievements ({len(unlocked)}/{len(ACHIEVEMENTS)})",
            YELLOW,
            topleft=(panel.x + 280, panel.y + 22),
        )
        for idx, ach in enumerate(ACHIEVEMENTS):
            done = ach["id"] in unlocked
            mark = "[X]" if done else "[ ]"
            color = (125, 235, 140) if done else (150, 160, 175)
            self.draw_text(
                surface,
                self.font_small,
                f"{mark} {ach['title']}",
                color,
                topleft=(panel.x + 280, panel.y + 64 + idx * 42),
            )

        self.stats_buttons.draw(surface, self.font_small)

    def draw_paused(self, surface=None):
        """Render semi-transparent pause overlay with action buttons."""
        surface = surface or self.screen
        surface.blit(self._dim_surface, (0, 0))
        self.draw_text(surface, self.font_large, "PAUSED", WHITE, center=(WIDTH // 2, 185))
        self.pause_buttons.draw(surface, self.font_small)

    def trigger_flap(self):
        """Make the bird flap, emit feather puffs, and play the flap sound."""
        self.bird.flap()
        skin = BIRD_SKINS.get(self.bird.skin_id, BIRD_SKINS["classic"])
        self.particles.emit_flap(
            self.bird.x, self.bird.y + self.bird.size // 2, color=skin["trail"]
        )
        self.play_sound("flap")

    def handle_events(self):
        """Process Pygame input events; return False to quit."""
        flap_keys = self.get_flap_keys()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEMOTION:
                pos = self.screen_to_canvas(event.pos)
                if self.state == MENU:
                    self.menu_buttons.handle_mouse_move(pos)
                elif self.state == SKINS:
                    self.skin_buttons.handle_mouse_move(pos)
                elif self.state == SETTINGS:
                    self.settings_buttons.handle_mouse_move(pos)
                elif self.state == PAUSED:
                    self.pause_buttons.handle_mouse_move(pos)
                elif self.state == STATS:
                    self.stats_buttons.handle_mouse_move(pos)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = self.screen_to_canvas(event.pos)
                if self.state == MENU:
                    self.menu_buttons.handle_click(pos)
                elif self.state == SKINS:
                    self.skin_buttons.handle_click(pos)
                elif self.state == SETTINGS:
                    self.settings_buttons.handle_click(pos)
                elif self.state == PAUSED:
                    self.pause_buttons.handle_click(pos)
                elif self.state == STATS:
                    self.stats_buttons.handle_click(pos)
                elif self.state == GET_READY:
                    self.state = PLAYING
                    self.trigger_flap()
                elif self.state == PLAYING and self.resume_countdown <= 0.0:
                    self.trigger_flap()
                elif self.state == GAME_OVER:
                    self.reset_game()
                    self.state = GET_READY

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state in (SKINS, SETTINGS, STATS):
                        self.state = MENU
                        continue
                    return False
                if event.key == pygame.K_m:
                    muted = self.audio.toggle_mute()
                    self.storage.data["settings"]["muted"] = muted
                    self.storage.save()
                    if self.state == SETTINGS:
                        self.settings_buttons = self._build_settings_buttons()
                if event.key == pygame.K_h:
                    self._settings_toggle_bool("show_hitboxes")
                if event.key == pygame.K_k:
                    self._settings_toggle_bool("high_contrast")
                if event.key == pygame.K_F3:
                    self.show_telemetry = not self.show_telemetry
                if event.key == pygame.K_c and self.state in (MENU, SETTINGS):
                    self.toggle_practice_mode()
                if event.key == pygame.K_a and self.state in (MENU, GET_READY, PLAYING):
                    self.autopilot = not self.autopilot
                    self.audio.play("click")

                if self.state == MENU:
                    if event.key == pygame.K_UP:
                        self.menu_buttons.move_focus(-1)
                    elif event.key == pygame.K_DOWN:
                        self.menu_buttons.move_focus(1)
                    elif event.key == pygame.K_RETURN:
                        self.menu_buttons.activate_focused()
                    elif event.key == pygame.K_SPACE:
                        self._start_run()
                    elif event.key == pygame.K_d:
                        self._on_menu_cycle_difficulty()
                    elif event.key == pygame.K_1:
                        self.set_difficulty("easy")
                        self.play_sound("click")
                    elif event.key == pygame.K_2:
                        self.set_difficulty("normal")
                        self.play_sound("click")
                    elif event.key == pygame.K_3:
                        self.set_difficulty("hard")
                        self.play_sound("click")
                elif self.state == SKINS:
                    if event.key == pygame.K_UP:
                        self.skin_buttons.move_focus(-1)
                    elif event.key == pygame.K_DOWN:
                        self.skin_buttons.move_focus(1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.skin_buttons.activate_focused()
                elif self.state == SETTINGS:
                    if event.key == pygame.K_UP:
                        self.settings_buttons.move_focus(-1)
                    elif event.key == pygame.K_DOWN:
                        self.settings_buttons.move_focus(1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.settings_buttons.activate_focused()
                elif self.state == STATS:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.stats_buttons.activate_focused()
                elif self.state == GET_READY:
                    if event.key in flap_keys:
                        self.state = PLAYING
                        self.trigger_flap()
                elif self.state == PLAYING:
                    if event.key in flap_keys and self.resume_countdown <= 0.0:
                        self.trigger_flap()
                    elif event.key == pygame.K_p:
                        self.state = PAUSED
                elif self.state == PAUSED:
                    if event.key == pygame.K_p:
                        self._begin_resume_countdown()
                    elif event.key == pygame.K_UP:
                        self.pause_buttons.move_focus(-1)
                    elif event.key == pygame.K_DOWN:
                        self.pause_buttons.move_focus(1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.pause_buttons.activate_focused()
                elif self.state == GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = GET_READY
                    elif event.key in flap_keys:
                        self.reset_game()
                        self.state = MENU

        return True

    def run_benchmark(self, frames=1200):
        """Run deterministic headless simulation frames and return benchmark stats."""
        self.autopilot = True
        self.reset_game()
        self.state = PLAYING
        start = time.perf_counter()
        dt = 1.0 / FPS
        for _ in range(max(1, int(frames))):
            if self.state == GAME_OVER:
                self.reset_game()
                self.state = PLAYING
            self.update(dt)
            self.draw()
        elapsed = max(1e-6, time.perf_counter() - start)
        return {
            "frames": int(frames),
            "elapsed_s": elapsed,
            "fps": frames / elapsed,
            "score": self.score,
            "pipes_passed": self.pipes_passed,
        }

    def run(self):
        """Run the main game loop until the player quits."""
        running = True
        while running:
            dt = min(self.clock.tick(self.target_fps) / 1000.0, MAX_DT)
            running = self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


def main(argv=None):
    """Entry point for launching the game with CLI flags."""
    args = parse_args(argv)
    logger = configure_logging(debug=args.debug)
    logger.debug("Starting Flappybird with args=%s", vars(args))
    if args.benchmark is not None:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        with tempfile.TemporaryDirectory() as tmp:
            game = Game(
                muted=True,
                difficulty=args.difficulty or "normal",
                save_path=os.path.join(tmp, "bench_save.json"),
                seed=42 if args.seed is None else args.seed,
                autopilot=True,
            )
            stats = game.run_benchmark(args.benchmark)
            pygame.quit()
        print(
            f"Benchmark: {stats['frames']} frames in {stats['elapsed_s']:.3f}s "
            f"({stats['fps']:.1f} FPS) | score={stats['score']} pipes={stats['pipes_passed']}"
        )
        return
    game = Game(
        muted=True if args.mute else None,
        difficulty=args.difficulty,
        seed=args.seed,
        autopilot=args.autopilot,
        practice_mode=args.practice,
        fps=args.fps,
        skin=args.skin,
    )
    game.logger = logger
    game.run()
