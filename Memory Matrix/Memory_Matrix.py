import pygame
import random
import math
import sys

# ------------------------- Settings -------------------------
WIDTH, HEIGHT = 600, 600
FPS = 60
ROWS, COLS = 4, 4
CARD_SIZE = 100
MARGIN = 20
CARD_BACK = (50, 80, 150)
CARD_FACE = (255, 255, 240)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)

class Sparkle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self.angle = 0
        self.life = 1.0
        self.update_image()
    def update_image(self):
        self.image.fill((0, 0, 0, 0))
        alpha = int(255 * self.life)
        size = int(15 * self.life)
        points = []
        for i in range(4):
            ang = self.angle + i * math.pi/2
            dx = size * math.cos(ang)
            dy = size * math.sin(ang)
            points.append((15 + dx, 15 + dy))
        pygame.draw.polygon(self.image, (*GOLD, alpha), points)
        pygame.draw.circle(self.image, (255, 255, 255, alpha), (15, 15), size//2)
    def update(self):
        self.angle += 0.1
        self.life -= 0.02
        if self.life <= 0: self.kill()
        else: self.update_image()

class Card(pygame.sprite.Sprite):
    def __init__(self, x, y, pair_id):
        super().__init__()
        self.pair_id = pair_id
        self.is_face_up = False
        self.is_matched = False
        self.flip_progress = 0.0
        self.flip_dir = 0
        self.rect = pygame.Rect(x, y, CARD_SIZE, CARD_SIZE)
        self.update_image()
    def update_image(self):
        # For flip animation, scale width between 0 and CARD_SIZE
        if self.flip_dir != 0:
            scale_x = abs(math.cos(self.flip_progress * math.pi))  # smooth
            w = max(10, int(CARD_SIZE * scale_x))
        else:
            w = CARD_SIZE
        self.image = pygame.Surface((CARD_SIZE, CARD_SIZE))
        if self.is_matched:
            self.image.fill((220, 255, 220))
            pygame.draw.rect(self.image, GOLD, (0, 0, CARD_SIZE, CARD_SIZE), 3)
        elif self.flip_progress < 0.5:
            self.image.fill(CARD_BACK)
            pygame.draw.rect(self.image, WHITE, (5, 5, CARD_SIZE-10, CARD_SIZE-10), 2)
            for i in range(3):
                for j in range(3):
                    cx, cy = 20 + i*30, 20 + j*30
                    self.draw_star(self.image, (cx, cy), 8, WHITE)
        else:
            self.image.fill(CARD_FACE)
            pygame.draw.rect(self.image, BLACK, (0, 0, CARD_SIZE, CARD_SIZE), 2)
            font = pygame.font.Font(None, 60)
            text = font.render(str(self.pair_id), True, BLACK)
            text_rect = text.get_rect(center=(CARD_SIZE//2, CARD_SIZE//2))
            self.image.blit(text, text_rect)
            overlay = pygame.Surface((CARD_SIZE, CARD_SIZE), pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 30))
            self.image.blit(overlay, (0, 0))
        if w != CARD_SIZE:
            self.image = pygame.transform.scale(self.image, (w, CARD_SIZE))
        self.rect = self.image.get_rect(center=self.rect.center)

    def draw_star(self, surf, center, size, color):
        points = []
        for i in range(10):
            ang = i * math.pi/5
            r = size if i % 2 == 0 else size//2
            x = center[0] + r * math.cos(ang)
            y = center[1] + r * math.sin(ang)
            points.append((x, y))
        pygame.draw.polygon(surf, color, points)

    def flip(self):
        if not self.is_matched:
            self.flip_dir = 0.15 if not self.is_face_up else -0.15
            self.is_face_up = not self.is_face_up

    def update(self):
        if self.flip_dir != 0:
            self.flip_progress += self.flip_dir
            if self.flip_progress >= 1.0 or self.flip_progress <= 0.0:
                self.flip_dir = 0
                self.flip_progress = 1.0 if self.is_face_up else 0.0
            self.update_image()
        if self.is_matched and random.random() < 0.05:
            return Sparkle(self.rect.centerx, self.rect.centery)
        return None

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Memory Matrix - Fixed")
    clock = pygame.time.Clock()

    pairs = list(range(1, (ROWS*COLS)//2+1)) * 2
    random.shuffle(pairs)
    cards = pygame.sprite.Group()
    card_list = []
    for row in range(ROWS):
        for col in range(COLS):
            x = col * (CARD_SIZE + MARGIN) + MARGIN
            y = row * (CARD_SIZE + MARGIN) + MARGIN
            card = Card(x, y, pairs.pop())
            cards.add(card)
            card_list.append(card)

    sparkles = pygame.sprite.Group()
    selected = []
    can_flip = True
    wait_timer = 0
    game_won = False
    fireworks = []

    running = True
    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and can_flip and not game_won:
                pos = pygame.mouse.get_pos()
                for card in card_list:
                    if card.rect.collidepoint(pos) and not card.is_face_up and not card.is_matched:
                        card.flip()
                        selected.append(card)
                        break

        cards.update()
        for card in card_list:
            if card.is_matched:
                s = card.update()
                if s: sparkles.add(s)
        sparkles.update()

        if len(selected) == 2:
            can_flip = False
            if selected[0].pair_id == selected[1].pair_id:
                selected[0].is_matched = True
                selected[1].is_matched = True
                selected[0].update_image()
                selected[1].update_image()
                for _ in range(10):
                    sparkles.add(Sparkle(selected[0].rect.centerx, selected[0].rect.centery))
                    sparkles.add(Sparkle(selected[1].rect.centerx, selected[1].rect.centery))
                selected.clear()
                can_flip = True
            else:
                wait_timer += dt
                if wait_timer > 800:
                    selected[0].flip()
                    selected[1].flip()
                    selected.clear()
                    wait_timer = 0
                    can_flip = True

        if not game_won and all(c.is_matched for c in card_list):
            game_won = True
            for _ in range(30):
                fireworks.append([random.randint(0, WIDTH), HEIGHT,
                                  random.uniform(-3, 3), random.uniform(-8, -4),
                                  random.choice([RED, GREEN, BLUE, YELLOW])])

        if game_won:
            for f in fireworks[:]:
                f[0] += f[2]
                f[1] += f[3]
                f[3] += 0.2
                if f[1] > HEIGHT:
                    fireworks.remove(f)
                else:
                    pygame.draw.circle(screen, f[4], (int(f[0]), int(f[1])), 4)
            if random.random() < 0.1:
                fireworks.append([random.randint(0, WIDTH), HEIGHT,
                                  random.uniform(-3, 3), random.uniform(-8, -4),
                                  random.choice([RED, GREEN, BLUE, YELLOW])])

        screen.fill((20, 20, 30))
        for i in range(ROWS+1):
            y = i*(CARD_SIZE+MARGIN) + MARGIN//2
            pygame.draw.line(screen, (50, 50, 60), (MARGIN//2, y), (WIDTH-MARGIN//2, y), 2)
        for j in range(COLS+1):
            x = j*(CARD_SIZE+MARGIN) + MARGIN//2
            pygame.draw.line(screen, (50, 50, 60), (x, MARGIN//2), (x, HEIGHT-MARGIN//2), 2)

        cards.draw(screen)
        sparkles.draw(screen)

        for card in selected:
            if not card.is_matched:
                pygame.draw.rect(screen, GOLD, card.rect.inflate(6, 6), 3)

        if game_won:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            font = pygame.font.Font(None, 80)
            win_text = font.render("YOU WIN!", True, GOLD)
            screen.blit(win_text, (WIDTH//2-140, HEIGHT//2-40))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()