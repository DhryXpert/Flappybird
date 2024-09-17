"""Game constants, dimensions, physics, and color definitions."""

from typing import Dict, Tuple

ColorRGB = Tuple[int, int, int]

# Window & Loop
WIDTH: int = 800
HEIGHT: int = 600
GROUND_HEIGHT: int = 64
PLAYABLE_HEIGHT: int = HEIGHT - GROUND_HEIGHT
FPS: int = 60
MAX_DT: float = 0.05

# Physics & Obstacles
GRAVITY = 0.6
FLAP_STRENGTH = -12
PIPE_SPEED = 4
PIPE_GAP = 180
PIPE_SPACING = 320
PIPE_WIDTH = 60
PIPE_CAP_WIDTH = 80
PIPE_CAP_HEIGHT = 20
BIRD_SIZE = 25

# Persistence
HIGH_SCORE_FILE = "high_score.txt"
SAVE_DATA_FILE = "save_data.json"

# Configurable Flap Keybindings
FLAP_KEY_MAP = {
    "all": ("SPACE / UP / W", (32, 1073741906, 119)),
    "space": ("SPACE", (32,)),
    "up": ("UP ARROW", (1073741906,)),
    "w": ("W KEY", (119,)),
    "j": ("J KEY", (106,)),
}

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (135, 206, 235)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

# Game States
MENU = 0
PLAYING = 1
GAME_OVER = 2
PAUSED = 3
GET_READY = 4
SKINS = 5
SETTINGS = 6
STATS = 7

# Difficulty Presets
DIFFICULTIES = {
    "easy": {
        "label": "Easy",
        "gravity": 0.48,
        "flap_strength": -10.5,
        "pipe_speed": 3.4,
        "pipe_gap": 210,
        "pipe_spacing": 350,
        "speed_ramp": 0.06,
        "max_speed": 1.6,
    },
    "normal": {
        "label": "Normal",
        "gravity": 0.6,
        "flap_strength": -12.0,
        "pipe_speed": 4.0,
        "pipe_gap": 180,
        "pipe_spacing": 320,
        "speed_ramp": 0.1,
        "max_speed": 2.0,
    },
    "hard": {
        "label": "Hard",
        "gravity": 0.72,
        "flap_strength": -13.2,
        "pipe_speed": 4.8,
        "pipe_gap": 152,
        "pipe_spacing": 290,
        "speed_ramp": 0.14,
        "max_speed": 2.4,
    },
}

# Bird Skins Catalog
BIRD_SKINS = {
    "classic": {
        "name": "Classic Yellow",
        "cost": 0,
        "body": (255, 224, 32),
        "highlight": (255, 255, 165),
        "wing": (245, 245, 220),
        "beak": (242, 72, 42),
        "trail": (255, 255, 235),
    },
    "bluejay": {
        "name": "Blue Jay",
        "cost": 5,
        "body": (56, 152, 236),
        "highlight": (150, 215, 255),
        "wing": (230, 242, 255),
        "beak": (255, 175, 45),
        "trail": (180, 228, 255),
    },
    "crimson": {
        "name": "Crimson",
        "cost": 10,
        "body": (222, 54, 62),
        "highlight": (255, 138, 132),
        "wing": (250, 215, 210),
        "beak": (255, 200, 50),
        "trail": (255, 170, 160),
    },
    "golden": {
        "name": "Golden Eagle",
        "cost": 20,
        "body": (255, 194, 24),
        "highlight": (255, 245, 170),
        "wing": (255, 235, 130),
        "beak": (220, 95, 20),
        "trail": (255, 225, 100),
    },
    "cyber": {
        "name": "Cyber Neon",
        "cost": 35,
        "body": (28, 228, 198),
        "highlight": (175, 255, 245),
        "wing": (210, 90, 255),
        "beak": (255, 64, 160),
        "trail": (110, 255, 230),
    },
}
