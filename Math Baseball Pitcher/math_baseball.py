"""
Math Baseball Pitcher
=====================
A kid-friendly educational game where players pitch baseballs at targets
showing the correct answer to math problems.

Control scheme:
    - Arrow keys: move the aiming cursor
    - Space bar: throw the ball toward the cursor
    - Before the game: choose target speed (1=Slow, 2=Medium, 3=Fast)
    - Mouse: only used to click the "Play Again" button (when game over)

Author: Senior Python Game Developer
Library: Pygame (no external assets required)
"""

import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# =============================================================================
# GAME CONFIGURATION - Adjust these values to change difficulty
# =============================================================================

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
FPS = 60

# Colors
SKY_BLUE = (135, 206, 235)
GRASS_GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
RED = (220, 53, 69)
DARK_RED = (139, 0, 0)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
YELLOW = (241, 196, 15)
ORANGE = (230, 126, 34)
PURPLE = (155, 89, 182)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
BROWN = (139, 90, 43)
DARK_BROWN = (101, 67, 33)

# Target colors for variety
TARGET_COLORS = [RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE]

# Math difficulty settings
MIN_NUMBER = 1
MAX_NUMBER_ADD = 12      # For addition: numbers up to 12
MAX_NUMBER_SUB = 15      # For subtraction: numbers up to 15
MAX_NUMBER_MUL = 10      # For multiplication: numbers up to 10

# Gameplay settings
STARTING_LIVES = 3
POINTS_PER_CORRECT = 10
# Default speed range (will be overwritten by user choice)
TARGET_SPEED_MIN_DEFAULT = 1.5
TARGET_SPEED_MAX_DEFAULT = 3.5
BALL_SPEED = 12          # How fast the ball travels
GRAVITY = 0.15           # Slight arc effect (set to 0 for linear)
TARGET_RADIUS = 40       # Size of answer targets
BALL_RADIUS = 12         # Size of the baseball

CURSOR_MOVE_STEP = 15    # Pixels per arrow key press


# =============================================================================
# SOUND GENERATION - Creates simple beep sounds without external files
# =============================================================================

def create_beep_sound(frequency=440, duration_ms=100, volume=0.3):
    """
    Generate a simple beep sound programmatically.
    Returns a pygame Sound object.
    """
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    
    # Create a buffer for the sound
    buf = bytes(
        int(127 + 127 * volume * math.sin(2 * math.pi * frequency * t / sample_rate))
        for t in range(n_samples)
        for _ in range(2)  # Stereo
    )
    
    sound = pygame.mixer.Sound(buffer=buf)
    return sound


# Pre-generate sounds
try:
    SOUND_CORRECT = create_beep_sound(frequency=880, duration_ms=150, volume=0.4)
    SOUND_WRONG = create_beep_sound(frequency=220, duration_ms=200, volume=0.3)
    SOUND_THROW = create_beep_sound(frequency=440, duration_ms=50, volume=0.2)
except:
    # Fallback if sound generation fails
    SOUND_CORRECT = None
    SOUND_WRONG = None
    SOUND_THROW = None


# =============================================================================
# MATH PROBLEM GENERATOR
# =============================================================================

def generate_math_problem():
    """
    Generate a random arithmetic problem suitable for primary students.
    
    Returns:
        tuple: (question_string, correct_answer)
    
    Operations:
        - Addition: a + b where a, b are 1-12
        - Subtraction: a - b where result is always positive
        - Multiplication: a × b where a, b are 1-10
    """
    operation = random.choice(['add', 'sub', 'mul'])
    
    if operation == 'add':
        a = random.randint(MIN_NUMBER, MAX_NUMBER_ADD)
        b = random.randint(MIN_NUMBER, MAX_NUMBER_ADD)
        question = f"{a} + {b} = ?"
        answer = a + b
        
    elif operation == 'sub':
        # Ensure positive result for kid-friendliness
        a = random.randint(MIN_NUMBER, MAX_NUMBER_SUB)
        b = random.randint(MIN_NUMBER, a)  # b <= a ensures positive result
        question = f"{a} - {b} = ?"
        answer = a - b
        
    else:  # multiplication
        a = random.randint(MIN_NUMBER, MAX_NUMBER_MUL)
        b = random.randint(MIN_NUMBER, MAX_NUMBER_MUL)
        question = f"{a} × {b} = ?"
        answer = a * b
    
    return question, answer


def generate_distractors(correct_answer, count=3):
    """
    Generate plausible wrong answers (distractors) for the math problem.
    
    The distractors are close to the correct answer to make the game
    challenging but fair.
    
    Args:
        correct_answer: The correct numerical answer
        count: Number of distractors to generate
    
    Returns:
        list: List of distractor numbers
    """
    distractors = set()
    attempts = 0
    max_attempts = 100
    
    while len(distractors) < count and attempts < max_attempts:
        attempts += 1
        
        # Generate distractors close to the correct answer
        offset = random.choice([-3, -2, -1, 1, 2, 3, 4, 5])
        distractor = correct_answer + offset
        
        # Ensure distractor is valid (positive and different from answer)
        if distractor > 0 and distractor != correct_answer:
            distractors.add(distractor)
    
    # Fill remaining slots with random numbers if needed
    while len(distractors) < count:
        distractor = random.randint(1, max(correct_answer + 10, 20))
        if distractor != correct_answer:
            distractors.add(distractor)
    
    return list(distractors)[:count]


# =============================================================================
# BALL CLASS - The baseball projectile
# =============================================================================

class Ball:
    """
    Represents the baseball that the player throws.
    
    The ball travels toward the clicked position with a slight
    gravity effect for a realistic arc.
    """
    
    def __init__(self, start_x, start_y, target_x, target_y):
        """
        Initialize the ball with starting position and target.
        
        Args:
            start_x, start_y: Starting position (pitcher location)
            target_x, target_y: Target position (mouse click)
        """
        self.x = start_x
        self.y = start_y
        self.radius = BALL_RADIUS
        self.active = True
        
        # Calculate velocity vector toward target
        dx = target_x - start_x
        dy = target_y - start_y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            # Normalize and scale by ball speed
            self.vx = (dx / distance) * BALL_SPEED
            self.vy = (dy / distance) * BALL_SPEED
        else:
            self.vx = 0
            self.vy = -BALL_SPEED
        
        # Rotation for visual effect
        self.rotation = 0
    
    def update(self):
        """
        Update ball position each frame.
        Applies velocity and gravity.
        """
        # Apply velocity
        self.x += self.vx
        self.y += self.vy
        
        # Apply gravity (makes the ball arc slightly)
        self.vy += GRAVITY
        
        # Rotate the ball for visual effect
        self.rotation += 5
        
        # Deactivate if off-screen
        if (self.x < -50 or self.x > SCREEN_WIDTH + 50 or
            self.y < -50 or self.y > SCREEN_HEIGHT + 50):
            self.active = False
    
    def draw(self, screen):
        """
        Draw the baseball with red stitching detail.
        """
        # Main white ball
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, GRAY, (int(self.x), int(self.y)), self.radius, 2)
        
        # Draw red stitching (simplified curved lines)
        stitch_offset = self.radius // 2
        
        # Left stitch marks
        for i in range(-2, 3):
            y_offset = i * 3
            pygame.draw.line(
                screen, RED,
                (int(self.x - stitch_offset - 2), int(self.y + y_offset)),
                (int(self.x - stitch_offset + 2), int(self.y + y_offset)),
                2
            )
        
        # Right stitch marks
        for i in range(-2, 3):
            y_offset = i * 3
            pygame.draw.line(
                screen, RED,
                (int(self.x + stitch_offset - 2), int(self.y + y_offset)),
                (int(self.x + stitch_offset + 2), int(self.y + y_offset)),
                2
            )
    
    def collides_with(self, target):
        """
        Check collision between the ball and a target.
        
        Args:
            target: Target object to check collision with
        
        Returns:
            bool: True if colliding, False otherwise
        """
        dx = self.x - target.x
        dy = self.y - target.y
        distance = math.sqrt(dx**2 + dy**2)
        return distance < (self.radius + target.radius)


# =============================================================================
# TARGET CLASS - Moving answer targets
# =============================================================================

class Target:
    """
    Represents a moving target displaying a number.
    
    Targets move horizontally back and forth at different speeds
    and heights, making the game challenging.
    """
    
    def __init__(self, value, y_position, speed, color, is_correct=False):
        """
        Initialize a target with a value and movement parameters.
        
        Args:
            value: The number displayed on this target
            y_position: Vertical position on screen
            speed: Horizontal movement speed
            color: Target color
            is_correct: Whether this target has the correct answer
        """
        self.value = value
        self.y = y_position
        self.speed = speed
        self.color = color
        self.is_correct = is_correct
        self.radius = TARGET_RADIUS
        
        # Start at random x position
        self.x = random.randint(self.radius + 50, SCREEN_WIDTH - self.radius - 50)
        
        # Random initial direction
        self.direction = random.choice([-1, 1])
        
        # Pulsing effect for visual appeal
        self.pulse = 0
        self.pulse_speed = 0.1
    
    def update(self):
        """
        Update target position (horizontal movement).
        Reverses direction at screen edges.
        """
        # Move horizontally
        self.x += self.speed * self.direction
        
        # Bounce off edges with padding
        if self.x <= self.radius + 20:
            self.x = self.radius + 20
            self.direction = 1
        elif self.x >= SCREEN_WIDTH - self.radius - 20:
            self.x = SCREEN_WIDTH - self.radius - 20
            self.direction = -1
        
        # Update pulse animation
        self.pulse += self.pulse_speed
    
    def draw(self, screen, font):
        """
        Draw the target with its number.
        
        Args:
            screen: Pygame display surface
            font: Font for rendering the number
        """
        # Calculate pulse effect (subtle size variation)
        pulse_offset = int(math.sin(self.pulse) * 3)
        current_radius = self.radius + pulse_offset
        
        # Draw outer glow/shadow
        pygame.draw.circle(
            screen, 
            (0, 0, 0, 50), 
            (int(self.x + 3), int(self.y + 3)), 
            current_radius
        )
        
        # Draw main circle with gradient effect (outer ring)
        darker_color = tuple(max(0, c - 40) for c in self.color)
        pygame.draw.circle(screen, darker_color, (int(self.x), int(self.y)), current_radius)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), current_radius - 4)
        
        # Draw highlight (top-left shine)
        highlight_x = int(self.x - current_radius // 3)
        highlight_y = int(self.y - current_radius // 3)
        lighter_color = tuple(min(255, c + 60) for c in self.color)
        pygame.draw.circle(screen, lighter_color, (highlight_x, highlight_y), current_radius // 4)
        
        # Draw the number
        text = font.render(str(self.value), True, WHITE)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        
        # Text shadow for better readability
        shadow = font.render(str(self.value), True, BLACK)
        shadow_rect = shadow.get_rect(center=(int(self.x) + 2, int(self.y) + 2))
        screen.blit(shadow, shadow_rect)
        screen.blit(text, text_rect)


# =============================================================================
# PITCHER (PLAYER) CLASS
# =============================================================================

class Pitcher:
    """
    Represents the player character (the pitcher).
    
    Displays at the bottom center of the screen and shows
    an aiming line toward the cursor.
    """
    
    def __init__(self):
        """Initialize the pitcher at the bottom center."""
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 80
        self.body_height = 50
        self.body_width = 30
        
        # Animation state
        self.throw_animation = 0
    
    def update(self, throwing=False):
        """
        Update pitcher animation state.
        
        Args:
            throwing: Whether the pitcher is currently in throwing animation
        """
        if throwing:
            self.throw_animation = 10
        elif self.throw_animation > 0:
            self.throw_animation -= 1
    
    def draw(self, screen, cursor_pos):
        """
        Draw the pitcher character and aiming line toward the cursor.
        
        Args:
            screen: Pygame display surface
            cursor_pos: Current cursor position (for aiming line)
        """
        # Draw aiming dotted line
        self._draw_aim_line(screen, cursor_pos)
        
        # Calculate arm position based on throw animation
        arm_offset = self.throw_animation * 2
        
        # Draw body (simple stick figure style)
        # Legs
        pygame.draw.line(screen, DARK_BROWN, 
                        (self.x - 10, self.y + 20), 
                        (self.x - 15, self.y + 45), 4)
        pygame.draw.line(screen, DARK_BROWN, 
                        (self.x + 10, self.y + 20), 
                        (self.x + 15, self.y + 45), 4)
        
        # Body
        pygame.draw.ellipse(screen, BLUE, 
                           (self.x - 15, self.y - 10, 30, 35))
        
        # Arms
        # Left arm (glove hand)
        pygame.draw.line(screen, BROWN, 
                        (self.x - 15, self.y), 
                        (self.x - 35, self.y + 10), 4)
        # Glove
        pygame.draw.circle(screen, DARK_BROWN, (self.x - 38, self.y + 12), 8)
        
        # Right arm (throwing arm) - animated
        arm_end_x = self.x + 25 + arm_offset
        arm_end_y = self.y - 15 - arm_offset
        pygame.draw.line(screen, BROWN, 
                        (self.x + 15, self.y), 
                        (arm_end_x, arm_end_y), 4)
        
        # Head
        pygame.draw.circle(screen, BROWN, (self.x, self.y - 25), 15)
        
        # Cap
        pygame.draw.arc(screen, RED, 
                       (self.x - 18, self.y - 42, 36, 20), 
                       0, math.pi, 5)
        pygame.draw.rect(screen, RED, (self.x - 18, self.y - 35, 36, 8))
        # Cap brim
        pygame.draw.ellipse(screen, DARK_RED, 
                           (self.x - 5, self.y - 30, 25, 8))
        
        # Face details (simple)
        pygame.draw.circle(screen, BLACK, (self.x - 5, self.y - 27), 2)  # Left eye
        pygame.draw.circle(screen, BLACK, (self.x + 5, self.y - 27), 2)  # Right eye
        pygame.draw.arc(screen, BLACK, 
                       (self.x - 5, self.y - 25, 10, 8), 
                       0.2, math.pi - 0.2, 2)  # Smile
    
    def _draw_aim_line(self, screen, target_pos):
        """
        Draw a dotted aiming line from pitcher to target cursor.
        
        Args:
            screen: Pygame display surface
            target_pos: Target position (cursor)
        """
        start_x, start_y = self.x, self.y - 30
        end_x, end_y = target_pos
        
        # Calculate line properties
        dx = end_x - start_x
        dy = end_y - start_y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance == 0:
            return
        
        # Normalize direction
        dx /= distance
        dy /= distance
        
        # Draw dotted line
        dot_spacing = 15
        num_dots = int(distance / dot_spacing)
        
        for i in range(num_dots):
            dot_x = int(start_x + dx * i * dot_spacing)
            dot_y = int(start_y + dy * i * dot_spacing)
            
            pygame.draw.circle(screen, WHITE, (dot_x, dot_y), 3)
        
        # Draw arrowhead at the end
        arrow_size = 12
        angle = math.atan2(dy, dx)
        
        arrow_points = [
            (end_x, end_y),
            (end_x - arrow_size * math.cos(angle - 0.5),
             end_y - arrow_size * math.sin(angle - 0.5)),
            (end_x - arrow_size * math.cos(angle + 0.5),
             end_y - arrow_size * math.sin(angle + 0.5))
        ]
        pygame.draw.polygon(screen, WHITE, arrow_points)
    
    def get_throw_position(self):
        """
        Get the position from which the ball is thrown.
        
        Returns:
            tuple: (x, y) position for ball spawn
        """
        return (self.x + 25, self.y - 30)


# =============================================================================
# MAIN GAME CLASS
# =============================================================================

class Game:
    """
    Main game controller class.
    
    Manages game state, rendering, and logic for Math Baseball Pitcher.
    """
    
    def __init__(self):
        """Initialize the game."""
        # Set up display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Math Baseball Pitcher ⚾ (Arrow Keys + Space)")
        self.clock = pygame.time.Clock()
        
        # Load fonts
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.font_target = pygame.font.Font(None, 42)
        
        # Game state
        self.running = True
        self.game_over = False
        self.score = 0
        self.lives = STARTING_LIVES
        self.high_score = 0
        
        # Flash effect state
        self.flash_color = None
        self.flash_timer = 0
        
        # Game objects
        self.pitcher = Pitcher()
        self.balls = []
        self.targets = []
        
        # Current question
        self.question = ""
        self.correct_answer = 0
        
        # Cursor for keyboard aiming (replaces mouse)
        self.cursor_x = SCREEN_WIDTH // 2
        self.cursor_y = SCREEN_HEIGHT // 2 - 100
        
        # Target speed range (will be set by user choice)
        self.target_speed_min = TARGET_SPEED_MIN_DEFAULT
        self.target_speed_max = TARGET_SPEED_MAX_DEFAULT
        
        # Show speed selection menu before anything else
        self.choose_target_speed()
        
        # Initialize first round
        self._new_round()
    
    def choose_target_speed(self):
        """
        Display a speed selection menu (Slow, Medium, Fast)
        and set self.target_speed_min / max accordingly.
        """
        self.screen.fill(WHITE)
        title = self.font_large.render("CHOOSE TARGET SPEED", True, BLUE)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        options = [
            "1 : Slow   (targets move slowly)",
            "2 : Medium (normal speed)",
            "3 : Fast   (targets move quickly)"
        ]
        y = 200
        for opt in options:
            text = self.font_medium.render(opt, True, BLACK)
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, y))
            y += 60
        
        prompt = self.font_small.render("Press 1, 2 or 3", True, RED)
        self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, y + 40))
        
        pygame.display.flip()
        
        # Wait for valid key
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        # Slow: 0.8 - 2.0
                        self.target_speed_min = 0.8
                        self.target_speed_max = 2.0
                        return
                    elif event.key == pygame.K_2:
                        # Medium: 1.5 - 3.5 (default)
                        self.target_speed_min = 1.5
                        self.target_speed_max = 3.5
                        return
                    elif event.key == pygame.K_3:
                        # Fast: 3.0 - 5.5
                        self.target_speed_min = 3.0
                        self.target_speed_max = 5.5
                        return
    
    def _new_round(self):
        """
        Set up a new round with a new question and targets.
        """
        # Generate new math problem
        self.question, self.correct_answer = generate_math_problem()
        
        # Generate distractor answers
        distractors = generate_distractors(self.correct_answer)
        
        # Create all answer values and shuffle
        all_answers = [self.correct_answer] + distractors
        random.shuffle(all_answers)
        
        # Shuffle colors for variety
        colors = TARGET_COLORS.copy()
        random.shuffle(colors)
        
        # Create targets at different heights
        self.targets = []
        y_positions = [150, 220, 290, 360]  # Vertical positions for 4 targets
        
        for i, answer in enumerate(all_answers):
            # Use the chosen speed range
            speed = random.uniform(self.target_speed_min, self.target_speed_max)
            is_correct = (answer == self.correct_answer)
            
            target = Target(
                value=answer,
                y_position=y_positions[i],
                speed=speed,
                color=colors[i % len(colors)],
                is_correct=is_correct
            )
            self.targets.append(target)
        
        # Clear any existing balls
        self.balls = []
    
    def _flash_screen(self, color, duration=15):
        """
        Trigger a screen flash effect.
        
        Args:
            color: Color to flash
            duration: Number of frames to flash
        """
        self.flash_color = color
        self.flash_timer = duration
    
    def _handle_correct_hit(self):
        """Handle when the player hits the correct target."""
        self.score += POINTS_PER_CORRECT
        self._flash_screen(GREEN)
        
        if SOUND_CORRECT:
            SOUND_CORRECT.play()
        
        # Start new round after brief delay
        pygame.time.delay(300)
        self._new_round()
    
    def _handle_wrong_hit(self):
        """Handle when the player hits a wrong target."""
        self.lives -= 1
        self._flash_screen(RED)
        
        if SOUND_WRONG:
            SOUND_WRONG.play()
        
        if self.lives <= 0:
            self._game_over()
        else:
            pygame.time.delay(300)
            self._new_round()
    
    def _game_over(self):
        """Handle game over state."""
        self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
    
    def _restart_game(self):
        """Reset the game to starting state."""
        self.game_over = False
        self.score = 0
        self.lives = STARTING_LIVES
        self.balls = []
        self._new_round()
    
    def _move_cursor(self, dx, dy):
        """Move the aiming cursor by dx, dy pixels, keeping it on screen."""
        self.cursor_x += dx
        self.cursor_y += dy
        # Clamp to screen edges (with some margin)
        margin = 20
        self.cursor_x = max(margin, min(SCREEN_WIDTH - margin, self.cursor_x))
        self.cursor_y = max(margin, min(SCREEN_HEIGHT - margin, self.cursor_y))
    
    def _handle_events(self):
        """
        Process all pygame events (input handling).
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # Arrow keys move the cursor
                if event.key == pygame.K_LEFT:
                    self._move_cursor(-CURSOR_MOVE_STEP, 0)
                elif event.key == pygame.K_RIGHT:
                    self._move_cursor(CURSOR_MOVE_STEP, 0)
                elif event.key == pygame.K_UP:
                    self._move_cursor(0, -CURSOR_MOVE_STEP)
                elif event.key == pygame.K_DOWN:
                    self._move_cursor(0, CURSOR_MOVE_STEP)
                # Space bar throws the ball
                elif event.key == pygame.K_SPACE and not self.game_over:
                    self._throw_ball()
                # ESC to quit
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
                # R to restart (when game over)
                elif event.key == pygame.K_r and self.game_over:
                    self._restart_game()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Mouse clicks only affect the restart button when game over
                if self.game_over:
                    mouse_pos = pygame.mouse.get_pos()
                    button_rect = pygame.Rect(
                        SCREEN_WIDTH // 2 - 100,
                        SCREEN_HEIGHT // 2 + 50,
                        200, 50
                    )
                    if button_rect.collidepoint(mouse_pos):
                        self._restart_game()
    
    def _throw_ball(self):
        """
        Create a new ball thrown toward the current cursor position.
        """
        throw_x, throw_y = self.pitcher.get_throw_position()
        ball = Ball(throw_x, throw_y, self.cursor_x, self.cursor_y)
        self.balls.append(ball)
        
        # Trigger throw animation
        self.pitcher.update(throwing=True)
        
        if SOUND_THROW:
            SOUND_THROW.play()
    
    def _update(self):
        """
        Update all game objects and check collisions.
        """
        if self.game_over:
            return
        
        # Update pitcher animation
        self.pitcher.update()
        
        # Update targets
        for target in self.targets:
            target.update()
        
        # Update balls and check collisions
        balls_to_remove = []
        
        for ball in self.balls:
            ball.update()
            
            if not ball.active:
                balls_to_remove.append(ball)
                continue
            
            # Check collision with targets
            for target in self.targets:
                if ball.collides_with(target):
                    if target.is_correct:
                        self._handle_correct_hit()
                    else:
                        self._handle_wrong_hit()
                    balls_to_remove.append(ball)
                    break
        
        # Remove inactive balls
        for ball in balls_to_remove:
            if ball in self.balls:
                self.balls.remove(ball)
        
        # Update flash effect
        if self.flash_timer > 0:
            self.flash_timer -= 1
    
    def _draw_background(self):
        """Draw the game background (sky and field)."""
        # Sky gradient (simplified)
        self.screen.fill(SKY_BLUE)
        
        # Draw some clouds
        cloud_color = (255, 255, 255)
        pygame.draw.ellipse(self.screen, cloud_color, (100, 50, 80, 40))
        pygame.draw.ellipse(self.screen, cloud_color, (130, 40, 60, 35))
        pygame.draw.ellipse(self.screen, cloud_color, (160, 55, 70, 30))
        
        pygame.draw.ellipse(self.screen, cloud_color, (600, 70, 90, 45))
        pygame.draw.ellipse(self.screen, cloud_color, (640, 60, 70, 40))
        pygame.draw.ellipse(self.screen, cloud_color, (680, 75, 60, 35))
        
        # Draw grass/field at bottom
        pygame.draw.rect(self.screen, GRASS_GREEN, 
                        (0, SCREEN_HEIGHT - 120, SCREEN_WIDTH, 120))
        
        # Draw darker grass stripes
        darker_green = (28, 120, 28)
        for i in range(0, SCREEN_WIDTH, 60):
            if (i // 60) % 2 == 0:
                pygame.draw.rect(self.screen, darker_green,
                               (i, SCREEN_HEIGHT - 120, 30, 120))
        
        # Draw pitcher's mound
        pygame.draw.ellipse(self.screen, BROWN,
                           (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 100, 100, 30))
        pygame.draw.ellipse(self.screen, (160, 110, 60),
                           (SCREEN_WIDTH // 2 - 45, SCREEN_HEIGHT - 97, 90, 24))
    
    def _draw_cursor(self):
        """Draw the aiming cursor (a crosshair)."""
        # Outer circle
        pygame.draw.circle(self.screen, WHITE, (self.cursor_x, self.cursor_y), 15, 2)
        pygame.draw.circle(self.screen, RED, (self.cursor_x, self.cursor_y), 5)
        # Crosshair lines
        pygame.draw.line(self.screen, WHITE, 
                         (self.cursor_x - 25, self.cursor_y),
                         (self.cursor_x - 10, self.cursor_y), 2)
        pygame.draw.line(self.screen, WHITE,
                         (self.cursor_x + 10, self.cursor_y),
                         (self.cursor_x + 25, self.cursor_y), 2)
        pygame.draw.line(self.screen, WHITE,
                         (self.cursor_x, self.cursor_y - 25),
                         (self.cursor_x, self.cursor_y - 10), 2)
        pygame.draw.line(self.screen, WHITE,
                         (self.cursor_x, self.cursor_y + 10),
                         (self.cursor_x, self.cursor_y + 25), 2)
    
    def _draw_ui(self):
        """Draw the user interface (score, lives, question)."""
        # Draw question box at top
        question_box = pygame.Rect(SCREEN_WIDTH // 2 - 200, 10, 400, 60)
        pygame.draw.rect(self.screen, WHITE, question_box, border_radius=10)
        pygame.draw.rect(self.screen, BLACK, question_box, 3, border_radius=10)
        
        # Draw question text
        question_text = self.font_medium.render(self.question, True, BLACK)
        question_rect = question_text.get_rect(center=question_box.center)
        self.screen.blit(question_text, question_rect)
        
        # Draw score (top left)
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        score_shadow = self.font_small.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_shadow, (12, 12))
        self.screen.blit(score_text, (10, 10))
        
        # Draw high score
        high_text = self.font_small.render(f"Best: {self.high_score}", True, WHITE)
        high_shadow = self.font_small.render(f"Best: {self.high_score}", True, BLACK)
        self.screen.blit(high_shadow, (12, 47))
        self.screen.blit(high_text, (10, 45))
        
        # Draw lives (top right) as hearts
        heart_x = SCREEN_WIDTH - 40
        for i in range(self.lives):
            self._draw_heart(heart_x - i * 40, 25, RED)
    
    def _draw_heart(self, x, y, color):
        """
        Draw a heart shape at the specified position.
        
        Args:
            x, y: Center position
            color: Heart color
        """
        # Simple heart using circles and triangle
        pygame.draw.circle(self.screen, color, (x - 7, y - 3), 10)
        pygame.draw.circle(self.screen, color, (x + 7, y - 3), 10)
        pygame.draw.polygon(self.screen, color, [
            (x - 17, y),
            (x + 17, y),
            (x, y + 18)
        ])
    
    def _draw_game_over(self):
        """Draw the game over screen."""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over text
        go_text = self.font_large.render("GAME OVER", True, RED)
        go_rect = go_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(go_text, go_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(score_text, score_rect)
        
        # High score
        if self.score >= self.high_score:
            hs_text = self.font_small.render("NEW HIGH SCORE!", True, YELLOW)
        else:
            hs_text = self.font_small.render(f"High Score: {self.high_score}", True, LIGHT_GRAY)
        hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(hs_text, hs_rect)
        
        # Restart button
        button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 60, 200, 50)
        
        # Check if mouse is hovering
        mouse_pos = pygame.mouse.get_pos()
        if button_rect.collidepoint(mouse_pos):
            button_color = GREEN
        else:
            button_color = (50, 150, 50)
        
        pygame.draw.rect(self.screen, button_color, button_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, button_rect, 3, border_radius=10)
        
        restart_text = self.font_small.render("Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=button_rect.center)
        self.screen.blit(restart_text, restart_rect)
        
        # Instruction
        inst_text = self.font_small.render("Press R or click button to restart", True, LIGHT_GRAY)
        inst_rect = inst_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(inst_text, inst_rect)
    
    def _draw(self):
        """
        Render all game elements to the screen.
        """
        # Draw background
        self._draw_background()
        
        # Draw targets
        for target in self.targets:
            target.draw(self.screen, self.font_target)
        
        # Draw pitcher (with aiming line to cursor)
        self.pitcher.draw(self.screen, (self.cursor_x, self.cursor_y))
        
        # Draw balls
        for ball in self.balls:
            ball.draw(self.screen)
        
        # Draw aiming cursor
        self._draw_cursor()
        
        # Draw UI
        self._draw_ui()
        
        # Draw flash effect
        if self.flash_timer > 0 and self.flash_color:
            flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surface.fill(self.flash_color)
            flash_surface.set_alpha(int(100 * (self.flash_timer / 15)))
            self.screen.blit(flash_surface, (0, 0))
        
        # Draw game over screen if needed
        if self.game_over:
            self._draw_game_over()
        
        # Draw instructions (first few seconds)
        if self.score == 0 and self.lives == STARTING_LIVES and not self.game_over:
            inst1 = self.font_small.render("Use ARROW KEYS to move the cursor", True, WHITE)
            inst2 = self.font_small.render("Press SPACE to throw the ball", True, WHITE)
            inst1_shadow = self.font_small.render("Use ARROW KEYS to move the cursor", True, BLACK)
            inst2_shadow = self.font_small.render("Press SPACE to throw the ball", True, BLACK)
            
            self.screen.blit(inst1_shadow, (SCREEN_WIDTH // 2 - inst1.get_width() // 2 + 2, SCREEN_HEIGHT - 75))
            self.screen.blit(inst1, (SCREEN_WIDTH // 2 - inst1.get_width() // 2, SCREEN_HEIGHT - 77))
            self.screen.blit(inst2_shadow, (SCREEN_WIDTH // 2 - inst2.get_width() // 2 + 2, SCREEN_HEIGHT - 45))
            self.screen.blit(inst2, (SCREEN_WIDTH // 2 - inst2.get_width() // 2, SCREEN_HEIGHT - 47))
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """
        Main game loop.
        """
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    print("=" * 50)
    print("  Math Baseball Pitcher")
    print("  Educational Math Game for Kids")
    print("=" * 50)
    print("\nStarting game...\n")
    print("Controls:")
    print("  - Arrow keys: move aiming cursor")
    print("  - Space bar: throw the ball")
    print("  - ESC: quit")
    print("  - R: restart (when game over)")
    print("-" * 50)
    
    game = Game()
    game.run()