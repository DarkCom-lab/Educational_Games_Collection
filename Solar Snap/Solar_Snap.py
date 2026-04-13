import pygame
import math
import random
import sys

# ------------------------- Settings -------------------------
WIDTH, HEIGHT = 1000, 700
FPS = 60
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
ORBIT_COLOR = (60, 60, 80)

ORBIT_RADII = {"Mercury": 80, "Venus": 120, "Earth": 160, "Mars": 200,
               "Jupiter": 260, "Saturn": 320, "Uranus": 380, "Neptune": 440}

PLANET_INFO = {
    "Mercury": ((169, 169, 169), 8),
    "Venus": ((255, 198, 73), 10),
    "Earth": ((0, 150, 255), 11),
    "Mars": ((255, 80, 0), 9),
    "Jupiter": ((255, 180, 100), 22),
    "Saturn": ((210, 180, 140), 20),
    "Uranus": ((173, 216, 230), 16),
    "Neptune": ((50, 50, 200), 15)
}

# ------------------------- Helper Functions -------------------------
def draw_gradient_circle(surface, center, radius, color1, color2):
    for r in range(radius, 0, -1):
        alpha = r / radius
        c = [int(color1[i] * alpha + color2[i] * (1-alpha)) for i in range(3)]
        pygame.draw.circle(surface, c, center, r)

# ------------------------- Planet Sprite -------------------------
class Planet(pygame.sprite.Sprite):
    def __init__(self, name, x, y, is_placed=False):
        super().__init__()
        self.name = name
        self.base_color, self.radius = PLANET_INFO[name]
        self.orbit_radius = ORBIT_RADII[name] if is_placed else 0
        self.angle = random.uniform(0, 2*math.pi) if is_placed else 0
        self.is_placed = is_placed
        self.pos = [float(x), float(y)]
        self.scale = 1.0
        self.update_image()

    def update_image(self):
        size = int((self.radius*2 + 20) * self.scale)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size//2, size//2)
        r = int(self.radius * self.scale)

        draw_gradient_circle(self.image, center, r, self.base_color, WHITE)

        # Special features
        if self.name == "Jupiter":
            for i in range(-2, 3):
                y_off = i * 6
                rect = pygame.Rect(center[0]-r, center[1]-3+y_off, r*2, 6)
                pygame.draw.ellipse(self.image, (200, 140, 80), rect)
            spot = (center[0] + int(r*0.4), center[1] + int(r*0.2))
            pygame.draw.ellipse(self.image, (200, 80, 80), (*spot, 8, 6))
        elif self.name == "Saturn":
            ring_rect = pygame.Rect(center[0]-int(r*1.8), center[1]-4, int(r*3.6), 8)
            pygame.draw.ellipse(self.image, (180, 160, 140), ring_rect, 3)
            pygame.draw.ellipse(self.image, (140, 120, 100), ring_rect.inflate(-6, -2), 2)
        elif self.name == "Earth":
            pygame.draw.circle(self.image, (0, 200, 0), (center[0]-5, center[1]-3), 5)
            pygame.draw.circle(self.image, (0, 200, 0), (center[0]+3, center[1]+4), 4)

        hl = (center[0] - r//3, center[1] - r//3)
        pygame.draw.circle(self.image, (255, 255, 255, 120), hl, r//3)

        self.rect = self.image.get_rect(center=(int(self.pos[0]), int(self.pos[1])))

    def update(self, center):
        if self.is_placed:
            self.angle += 0.008
            target_x = center[0] + self.orbit_radius * math.cos(self.angle)
            target_y = center[1] + self.orbit_radius * math.sin(self.angle)
            self.pos[0] += (target_x - self.pos[0]) * 0.08
            self.pos[1] += (target_y - self.pos[1]) * 0.08
            self.scale = 1.0
        self.rect.center = (int(self.pos[0]), int(self.pos[1]))

    def snap_to_orbit(self, center):
        self.is_placed = True
        self.orbit_radius = ORBIT_RADII[self.name]
        self.angle = math.atan2(self.pos[1]-center[1], self.pos[0]-center[0])

# ------------------------- Main Game -------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Solar Snap - Keyboard Controls")
    clock = pygame.time.Clock()
    center = (WIDTH//2, HEIGHT//2)

    # Create planets
    planet_names = list(PLANET_INFO.keys())
    random.shuffle(planet_names)
    inventory = []
    for i, name in enumerate(planet_names):
        x, y = WIDTH - 150, 100 + i * 65
        p = Planet(name, x, y)
        inventory.append(p)

    all_planets = pygame.sprite.Group(inventory)
    placed_planets = pygame.sprite.Group()

    selected_index = 0
    move_speed = 5
    font = pygame.font.Font(None, 28)

    # Stars background
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)) for _ in range(200)]

    running = True
    while running:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_TAB:
                    selected_index = (selected_index + 1) % len(inventory)
                elif event.key == pygame.K_SPACE and len(inventory) > 0:
                    selected_planet = inventory[selected_index]
                    dist = math.hypot(selected_planet.pos[0]-center[0], selected_planet.pos[1]-center[1])
                    if abs(dist - ORBIT_RADII[selected_planet.name]) < 40:
                        selected_planet.snap_to_orbit(center)
                        placed_planets.add(selected_planet)
                        inventory.pop(selected_index)
                        if inventory:
                            selected_index = selected_index % len(inventory)

        # Move selected planet with arrow keys
        keys = pygame.key.get_pressed()
        if inventory:
            selected_planet = inventory[selected_index]
            if keys[pygame.K_LEFT]:
                selected_planet.pos[0] -= move_speed
            if keys[pygame.K_RIGHT]:
                selected_planet.pos[0] += move_speed
            if keys[pygame.K_UP]:
                selected_planet.pos[1] -= move_speed
            if keys[pygame.K_DOWN]:
                selected_planet.pos[1] += move_speed
            # Keep within screen bounds
            selected_planet.pos[0] = max(20, min(WIDTH-20, selected_planet.pos[0]))
            selected_planet.pos[1] = max(20, min(HEIGHT-20, selected_planet.pos[1]))
            selected_planet.update(center)

        for p in all_planets:
            p.update(center)

        # Draw background
        screen.fill(BLACK)
        for x, y, size in stars:
            bright = 100 + 155 * (math.sin(pygame.time.get_ticks()*0.001 + x) * 0.5 + 0.5)
            pygame.draw.circle(screen, (bright, bright, bright), (x, y), size)

        # Orbits
        for r in ORBIT_RADII.values():
            pygame.draw.circle(screen, ORBIT_COLOR, center, r, 1)

        # Sun
        pulse = 40 + 5 * math.sin(pygame.time.get_ticks() * 0.005)
        for i in range(3):
            corona_radius = pulse + i*8
            alpha = 50 - i*10
            pygame.draw.circle(screen, (255, 200, 0, alpha), center, int(corona_radius))
        draw_gradient_circle(screen, center, int(pulse), (255, 220, 0), YELLOW)

        # Highlight correct orbit for selected planet
        if inventory:
            p = inventory[selected_index]
            expected_r = ORBIT_RADII[p.name]
            dist = math.hypot(p.pos[0]-center[0], p.pos[1]-center[1])
            if abs(dist - expected_r) < 40:
                pygame.draw.circle(screen, (100, 255, 100), center, expected_r, 3)

        all_planets.draw(screen)
        placed_planets.draw(screen)

        # Selection indicator and name label
        if inventory:
            p = inventory[selected_index]
            pygame.draw.rect(screen, (255, 255, 0), p.rect.inflate(10, 10), 3)
            name_surf = font.render(p.name, True, WHITE)
            name_rect = name_surf.get_rect(center=(p.rect.centerx, p.rect.top - 15))
            screen.blit(name_surf, name_rect)

        # UI instructions
        instructions = [
            "TAB: next planet",
            "ARROWS: move selected planet",
            "SPACE: snap to orbit (when close)"
        ]
        for i, line in enumerate(instructions):
            inst_surf = font.render(line, True, WHITE)
            screen.blit(inst_surf, (20, 20 + i*25))

        placed_text = font.render(f"Placed: {len(placed_planets)}/8", True, (100, 255, 100))
        screen.blit(placed_text, (20, HEIGHT - 40))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()