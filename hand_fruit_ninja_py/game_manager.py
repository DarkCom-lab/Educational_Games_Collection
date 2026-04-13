import pygame
import random
import math
import config
from fruit import Fruit
from bomb import Bomb

class GameManager:
    def __init__(self, screen, assets):
        self.screen = screen
        self.width = config.SCREEN_WIDTH
        self.height = config.SCREEN_HEIGHT
        self.assets = assets

        # Game state
        self.score = 0
        self.lives = config.INITIAL_LIVES
        self.game_over = False
        self.paused = False
        self.started = False

        # Spawn control
        self.spawn_timer = 0
        self.spawn_interval = config.SPAWN_INTERVAL_MS
        self.fruit_speed = config.BASE_SPEED

        # Sprite group
        self.fruits = pygame.sprite.Group()

        # Visual effects
        self.slice_effects = []   # each: {'x','y','lifetime','type'}

    def start(self):
        """Reset and start a new game."""
        self.score = 0
        self.lives = config.INITIAL_LIVES
        self.game_over = False
        self.paused = False
        self.started = True
        self.spawn_timer = 0
        self.fruits.empty()
        self.slice_effects.clear()
        self.fruit_speed = config.BASE_SPEED

    def spawn_fruit(self):
        """Create a new fruit or bomb and add it to the game."""
        # 15% chance of bomb
        if random.random() < config.BOMB_CHANCE:
            fruit_type = 'bomb'
            image = self.assets['bomb']
            half_image = None
        else:
            fruit_type = random.choice(['melon', 'orange', 'pomegranate', 'guava'])
            image = self.assets[fruit_type]
            half_image = self.assets[f'half_{fruit_type}']

        x = random.randint(40, self.width - 40)
        y = self.height + 50

        if fruit_type == 'bomb':
            fruit = Bomb(x, y, image, self.assets.get('explosion'))
        else:
            fruit = Fruit(fruit_type, x, y, image, half_image)

        # Set trajectory based on speed setting
        speed_mult = self.fruit_speed / config.BASE_SPEED
        fruit.speed_x = random.uniform(config.MIN_SPEED_X, config.MAX_SPEED_X) * speed_mult
        fruit.speed_y = random.uniform(config.MIN_SPEED_Y, config.MAX_SPEED_Y) * speed_mult
        fruit.gravity = config.GRAVITY * speed_mult

        self.fruits.add(fruit)

    def update(self, dt):
        """Update game logic. dt is milliseconds since last frame."""
        if not self.started or self.game_over or self.paused:
            return

        # Spawning
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_fruit()
            self.spawn_timer = 0

        # Update all fruits and bombs
        for fruit in list(self.fruits):
            if not fruit.update(dt):
                fruit.kill()

        # Update slice effects
        for effect in self.slice_effects[:]:
            effect['lifetime'] -= dt
            if effect['lifetime'] <= 0:
                self.slice_effects.remove(effect)

        # Optional: difficulty scaling (uncomment to enable)
        # self.fruit_speed = config.BASE_SPEED + self.score * 0.02
        # self.spawn_interval = max(400, config.SPAWN_INTERVAL_MS - self.score * 5)

    def check_slice(self, hand_x, hand_y):
        """Check if hand cursor hits any fruit/bomb. Returns True if something was sliced."""
        if not self.started or self.game_over or self.paused:
            return False

        sliced_anything = False
        for fruit in self.fruits:
            if fruit.sliced:
                continue
            if fruit.is_hit(hand_x, hand_y):
                fruit.sliced = True

                if fruit.type == 'bomb':
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    self.slice_effects.append({
                        'x': fruit.rect.centerx,
                        'y': fruit.rect.centery,
                        'lifetime': 500,
                        'type': 'explosion'
                    })
                else:
                    self.score += config.FRUIT_POINTS
                    # Make sliced fruit fly away
                    fruit.speed_x = random.uniform(-10, 10)
                    fruit.speed_y = -15
                    self.slice_effects.append({
                        'x': fruit.rect.centerx,
                        'y': fruit.rect.centery,
                        'lifetime': 300,
                        'type': 'slice'
                    })

                sliced_anything = True
                break   # Only one slice per frame

        return sliced_anything

    def draw(self):
        """Render all game elements."""
        # Background
        if self.assets.get('background'):
            self.screen.blit(self.assets['background'], (0, 0))
        else:
            self.screen.fill(config.COLOR_BACKGROUND)

        # Fruits and bombs
        for fruit in self.fruits:
            fruit.draw(self.screen)

        # Slice effects (glowing circles)
        for effect in self.slice_effects:
            alpha = effect['lifetime'] / (500 if effect['type'] == 'explosion' else 300)
            if alpha <= 0:
                continue
            color = config.COLOR_EXPLOSION if effect['type'] == 'explosion' else config.COLOR_SLICE_EFFECT
            radius = int(40 * alpha)
            if radius > 0:
                surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                pygame.draw.circle(surf, (*color, int(200 * alpha)), (radius, radius), radius)
                self.screen.blit(surf, (effect['x'] - radius, effect['y'] - radius))

        # UI: Score and Lives
        font = pygame.font.SysFont('Comic Sans MS', 28, bold=True)
        score_surf = font.render(f'Score: {self.score}', True, config.COLOR_TEXT)
        lives_surf = font.render(f'Lives: {self.lives}', True, config.COLOR_TEXT)
        self.screen.blit(score_surf, (20, 20))
        self.screen.blit(lives_surf, (20, 55))

        # Lives icons
        for i in range(config.INITIAL_LIVES):
            img = self.assets['white_lives'] if i < self.lives else self.assets['red_lives']
            if img:
                self.screen.blit(img, (140 + i * 35, 45))

        # Pause overlay
        if self.paused:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            pause_font = pygame.font.SysFont('Comic Sans MS', 48, bold=True)
            text = pause_font.render('PAUSED', True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.width//2, self.height//2))
            self.screen.blit(text, text_rect)
            small_font = pygame.font.SysFont('Comic Sans MS', 24)
            hint = small_font.render('Press P to resume', True, (200, 200, 200))
            hint_rect = hint.get_rect(center=(self.width//2, self.height//2 + 50))
            self.screen.blit(hint, hint_rect)

        # Game Over overlay
        if self.game_over:
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            self.screen.blit(overlay, (0, 0))
            go_font = pygame.font.SysFont('Comic Sans MS', 56, bold=True)
            text = go_font.render('GAME OVER', True, (255, 50, 50))
            text_rect = text.get_rect(center=(self.width//2, self.height//2 - 40))
            self.screen.blit(text, text_rect)
            score_font = pygame.font.SysFont('Comic Sans MS', 36)
            final_score = score_font.render(f'Final Score: {self.score}', True, (255, 255, 255))
            fs_rect = final_score.get_rect(center=(self.width//2, self.height//2 + 20))
            self.screen.blit(final_score, fs_rect)
            restart_font = pygame.font.SysFont('Comic Sans MS', 24)
            restart_text = restart_font.render('Press R to restart', True, (200, 200, 200))
            rt_rect = restart_text.get_rect(center=(self.width//2, self.height//2 + 70))
            self.screen.blit(restart_text, rt_rect)