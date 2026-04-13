import pygame
import random
import math
import sys

WIDTH, HEIGHT = 800, 400
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (50, 200, 50)
RED = (255, 50, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 0)

TARGET_X = 150
NOTE_SPEED = 320
LANE_Y = [120, 200, 280]  # three lanes
FROG_LANE_INDEX = 1  # start in middle

class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.image = pygame.Surface((10, 10), pygame.SRCALPHA)
        self.color = color
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = [random.uniform(-2, 2), random.uniform(-4, -1)]
        self.life = 1.0
    def update(self):
        self.rect.x += self.vel[0]
        self.rect.y += self.vel[1]
        self.vel[1] += 0.15
        self.life -= 0.02
        if self.life <= 0: self.kill()
        self.image.fill((0,0,0,0))
        alpha = int(255 * self.life)
        pygame.draw.circle(self.image, (*self.color, alpha), (5,5), int(5*self.life))

class Note(pygame.sprite.Sprite):
    def __init__(self, lane_index):
        super().__init__()
        self.lane = lane_index
        y = LANE_Y[lane_index]
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(WIDTH, y))
        self.hit = False
        self.trail = []
        self.update_image()
    def update_image(self):
        self.image.fill((0,0,0,0))
        pygame.draw.ellipse(self.image, BLACK, (5, 5, 50, 50))
        pygame.draw.ellipse(self.image, (100, 100, 100), (8, 8, 44, 44))
        pygame.draw.ellipse(self.image, (200, 200, 200), (12, 12, 36, 36))
        pygame.draw.line(self.image, BLACK, (52, 15), (52, 45), 5)
        pygame.draw.circle(self.image, BLACK, (52, 12), 8)
        pygame.draw.circle(self.image, (255,255,255,150), (22, 18), 6)
    def update(self, dt):
        self.rect.x -= NOTE_SPEED * dt
        self.trail.append(self.rect.center)
        if len(self.trail) > 20: self.trail.pop(0)
        if self.rect.right < 0: self.kill()

class HitRing(pygame.sprite.Sprite):
    def __init__(self, x, y, color):
        super().__init__()
        self.x, self.y = x, y
        self.radius = 5
        self.color = color
        self.image = pygame.Surface((200, 200), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
    def update(self):
        self.radius += 10
        if self.radius > 120: self.kill()
        self.image.fill((0,0,0,0))
        pygame.draw.circle(self.image, (*self.color, 150 - int(self.radius)), (100, 100), int(self.radius), 4)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rhythm Frog - Move with arrows, press SPACE")
    clock = pygame.time.Clock()

    notes = pygame.sprite.Group()
    particles = pygame.sprite.Group()
    hit_rings = pygame.sprite.Group()
    score_popups = []  # list of lists: [text, x, y, timer, color]

    score = 0
    combo = 0
    frog_lane = 1  # middle
    font = pygame.font.Font(None, 36)
    big_font = pygame.font.Font(None, 60)

    frog_bob = 0
    blink = 0
    tongue_out = 0

    SPAWN_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(SPAWN_EVENT, 900)

    running = True
    dt = 0
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == SPAWN_EVENT:
                lane = random.randint(0, 2)
                notes.add(Note(lane))
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    frog_lane = max(0, frog_lane - 1)
                elif event.key == pygame.K_DOWN:
                    frog_lane = min(2, frog_lane + 1)
                elif event.key == pygame.K_SPACE:
                    hit = None
                    for note in notes:
                        if (abs(note.rect.centerx - TARGET_X) < 55 and 
                            note.lane == frog_lane and not note.hit):
                            hit = note
                            break
                    if hit:
                        diff = abs(hit.rect.centerx - TARGET_X)
                        if diff < 12:
                            points = 100; grade = "PERFECT!"; color = YELLOW
                        elif diff < 35:
                            points = 50; grade = "GOOD!"; color = BLUE
                        else:
                            points = 20; grade = "OK"; color = (200, 200, 0)
                        score += points * (1 + combo//5)
                        combo += 1
                        hit.hit = True
                        hit_rings.add(HitRing(hit.rect.centerx, hit.rect.centery, color))
                        score_popups.append([f"{grade} +{points}", hit.rect.centerx, hit.rect.centery-20, 50, color])
                        for _ in range(15):
                            particles.add(Particle(hit.rect.centerx, hit.rect.centery, color))
                        tongue_out = 15
                    else:
                        combo = 0
                        frog_y = LANE_Y[frog_lane]
                        score_popups.append(["MISS", TARGET_X, frog_y-40, 40, RED])
                        for _ in range(8):
                            particles.add(Particle(TARGET_X, frog_y, RED))

        dt = clock.tick(FPS) / 1000.0
        notes.update(dt)
        particles.update()
        hit_rings.update()
        for note in notes:
            if note.hit: note.kill()

        frog_bob = math.sin(pygame.time.get_ticks() * 0.008) * 5
        if blink > 0: blink -= 1
        elif random.random() < 0.003: blink = 8
        if tongue_out > 0: tongue_out -= 1

        screen.fill((30, 30, 40))
        # Lane lines
        for y in LANE_Y:
            pygame.draw.line(screen, (80, 80, 100), (0, y), (WIDTH, y), 2)

        # Note trails
        for note in notes:
            if len(note.trail) > 1:
                for i in range(1, len(note.trail)):
                    alpha = int(150 * i / len(note.trail))
                    pygame.draw.circle(screen, (255, 255, 255, alpha), note.trail[i], 5)
        notes.draw(screen)

        # Target line
        beat = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 10
        pygame.draw.line(screen, RED, (TARGET_X, 0), (TARGET_X, HEIGHT), 4)
        pygame.draw.line(screen, (255, 200, 200), (TARGET_X-beat, 0), (TARGET_X-beat, HEIGHT), 2)
        pygame.draw.line(screen, (255, 200, 200), (TARGET_X+beat, 0), (TARGET_X+beat, HEIGHT), 2)

        hit_rings.draw(screen)
        particles.draw(screen)

        # Frog in current lane
        frog_y = LANE_Y[frog_lane] + frog_bob
        frog_x = TARGET_X - 40
        pygame.draw.ellipse(screen, GREEN, (frog_x, frog_y-30, 80, 60))
        pygame.draw.ellipse(screen, (0, 150, 0), (frog_x, frog_y-30, 80, 60), 3)
        pygame.draw.circle(screen, GREEN, (frog_x+40, frog_y-45), 35)
        pygame.draw.circle(screen, (0, 150, 0), (frog_x+40, frog_y-45), 35, 3)
        eye_y = frog_y - 55
        left_eye = (frog_x+20, eye_y)
        right_eye = (frog_x+60, eye_y)
        pygame.draw.circle(screen, WHITE, left_eye, 14)
        pygame.draw.circle(screen, WHITE, right_eye, 14)
        if blink <= 0:
            pygame.draw.circle(screen, BLACK, (left_eye[0]+3, left_eye[1]), 7)
            pygame.draw.circle(screen, BLACK, (right_eye[0]+3, right_eye[1]), 7)
            pygame.draw.circle(screen, WHITE, (left_eye[0]-2, left_eye[1]-3), 3)
            pygame.draw.circle(screen, WHITE, (right_eye[0]-2, right_eye[1]-3), 3)
        else:
            pygame.draw.line(screen, BLACK, (left_eye[0]-10, left_eye[1]), (left_eye[0]+10, left_eye[1]), 4)
            pygame.draw.line(screen, BLACK, (right_eye[0]-10, right_eye[1]), (right_eye[0]+10, right_eye[1]), 4)
        pygame.draw.arc(screen, BLACK, (frog_x+15, frog_y-35, 50, 25), 0, math.pi, 3)
        if tongue_out > 0:
            tongue_x = frog_x + 40 + tongue_out*2
            pygame.draw.line(screen, RED, (frog_x+40, frog_y-20), (tongue_x, frog_y-15), 8)

        # Score popups
        for pop in score_popups[:]:
            text, x, y, timer, color = pop
            alpha = int(255 * (timer/50))
            surf = big_font if "PERFECT" in text else font
            text_surf = surf.render(text, True, color)
            text_surf.set_alpha(alpha)
            screen.blit(text_surf, (x-40, y - (50-timer)))
            pop[3] -= 1
            if pop[3] <= 0:
                score_popups.remove(pop)

        # UI
        score_surf = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_surf, (20, 20))
        combo_surf = font.render(f"Combo: {combo}", True, YELLOW if combo > 5 else WHITE)
        screen.blit(combo_surf, (20, 60))

        inst = font.render("Arrows: move lane   SPACE: hit note", True, WHITE)
        screen.blit(inst, (WIDTH//2 - 200, HEIGHT - 30))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()