"""Game constants, dimensions, physics, and color definitions."""

# Window & Loop
WIDTH = 800
HEIGHT = 600
GROUND_HEIGHT = 64
PLAYABLE_HEIGHT = HEIGHT - GROUND_HEIGHT
FPS = 60
MAX_DT = 0.05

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
