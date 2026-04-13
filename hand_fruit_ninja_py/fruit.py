import pygame
import math
import random
import config

class Fruit(pygame.sprite.Sprite):
    def __init__(self, fruit_type, x, y, image, half_image):
        super().__init__()
        self.type = fruit_type
        self.image = image
        self.half_image = half_image
        self.rect = self.image.get_rect(center=(x, y))
        self.speed_x = 0.0
        self.speed_y = 0.0
        self.gravity = config.GRAVITY
        self.rotation = 0.0
        self.rotation_speed = random.uniform(-2, 2)
        self.sliced = False
        self.sliced_time = 0      # milliseconds
        self.opacity = 255
        self.scale = 1.0
        self.wobble = random.uniform(0, 2 * math.pi)

    def update(self, dt):
        """
        Update position and state.
        dt : milliseconds since last frame.
        """
        # Normalize dt to a factor based on 60 FPS (16.67 ms per frame)
        frame_factor = dt / 16.67

        # Physics
        self.speed_y += self.gravity * frame_factor
        self.rect.x += self.speed_x * frame_factor
        self.rect.y += self.speed_y * frame_factor

        # Rotation
        self.rotation += self.rotation_speed * frame_factor

        if self.sliced:
            self.sliced_time += dt
            self.opacity = max(0, 255 - int(self.sliced_time * 5))
            if self.half_image:
                self.image = self.half_image.copy()
            else:
                self.image = self.image.copy()
            self.image.set_alpha(self.opacity)
            self.speed_y += 1.0 * frame_factor   # fall faster
            self.scale = 0.8 + 0.2 * math.sin(self.sliced_time * 0.002)

        # Bounce off side walls
        if self.rect.left < 0:
            self.rect.left = 0
            self.speed_x = abs(self.speed_x) * 0.7
        elif self.rect.right > config.SCREEN_WIDTH:
            self.rect.right = config.SCREEN_WIDTH
            self.speed_x = -abs(self.speed_x) * 0.7

        # Return False if fruit should be removed
        return self.rect.top < config.SCREEN_HEIGHT + 100 and self.opacity > 0

    def draw(self, screen):
        """Render the fruit with rotation and scaling."""
        if self.opacity <= 0:
            return

        # Rotate the image
        rotated = pygame.transform.rotate(self.image, self.rotation)

        # Apply scale if sliced
        if self.sliced:
            w, h = rotated.get_size()
            new_size = (int(w * self.scale), int(h * self.scale))
            rotated = pygame.transform.scale(rotated, new_size)

        # Get rect centered at the fruit's position
        rect = rotated.get_rect(center=self.rect.center)
        screen.blit(rotated, rect)

        # Optional: draw hitbox for debugging (uncomment if needed)
        # pygame.draw.circle(screen, (255,0,0), self.rect.center, 35, 1)

    def is_hit(self, hand_x, hand_y):
        """Check if the hand cursor collides with this fruit."""
        if self.sliced:
            return False
        dx = hand_x - self.rect.centerx
        dy = hand_y - self.rect.centery
        distance = math.hypot(dx, dy)
        return distance < config.HIT_RADIUS