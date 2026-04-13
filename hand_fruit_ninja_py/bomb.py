import pygame
import math
from fruit import Fruit
import config

class Bomb(Fruit):
    def __init__(self, x, y, image, explosion_image=None):
        super().__init__('bomb', x, y, image, None)
        self.explosion_image = explosion_image
        self.exploding = False
        self.explosion_timer = 30   # frames (at 60fps ~0.5 sec)

    def update(self, dt):
        # Call parent update for physics and basic state
        still_alive = super().update(dt)

        if self.sliced and not self.exploding:
            self.exploding = True
            if self.explosion_image:
                self.image = self.explosion_image
            self.speed_x = 0
            self.speed_y = 0

        if self.exploding:
            # Count down in frames (independent of dt for simplicity)
            self.explosion_timer -= 1
            if self.explosion_timer <= 0:
                return False
            # Pulsing size effect
            pulse = 1.0 + 0.3 * math.sin(pygame.time.get_ticks() * 0.002)
            self.scale = pulse

        return still_alive and not (self.exploding and self.explosion_timer <= 0)

    def draw(self, screen):
        if self.exploding:
            # Draw with fading opacity
            alpha = int(255 * (self.explosion_timer / 30))
            img = self.image.copy()
            img.set_alpha(alpha)
            rotated = pygame.transform.rotate(img, self.rotation)
            w, h = rotated.get_size()
            scaled = pygame.transform.scale(rotated,
                                            (int(w * self.scale), int(h * self.scale)))
            rect = scaled.get_rect(center=self.rect.center)
            screen.blit(scaled, rect)
        else:
            super().draw(screen)