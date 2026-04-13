# config.py

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Game settings
INITIAL_LIVES = 3
FRUIT_POINTS = 10
BOMB_PENALTY = 1          # lives lost per bomb
SPAWN_INTERVAL_MS = 1000  # milliseconds
BOMB_CHANCE = 0.15

# Physics
GRAVITY = 0.3
BASE_SPEED = 5.0
MIN_SPEED_X = -4.0
MAX_SPEED_X = 4.0
MIN_SPEED_Y = -18.0       # Higher launch (more negative = higher)
MAX_SPEED_Y = -14.0       # Higher launch

# Hand tracking
HAND_SMOOTHING = 0.15     # Lower = smoother cursor movement
HAND_SENSITIVITY = 1.0    # 1.0 = normal, >1 = more sensitive
CURSOR_RADIUS = 20
HIT_RADIUS = 35

# Colors (RGB)
COLOR_BACKGROUND = (30, 30, 50)
COLOR_CURSOR = (255, 255, 0)
COLOR_CURSOR_GLOW = (255, 255, 0, 100)
COLOR_SLICE_EFFECT = (255, 255, 0)
COLOR_EXPLOSION = (255, 50, 50)
COLOR_TEXT = (255, 255, 255)
COLOR_UI_BG = (0, 0, 0, 180)