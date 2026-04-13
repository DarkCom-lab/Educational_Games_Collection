import pygame
import random
import sys
import string

# Initialization
pygame.init()

# Screen & grid settings
CELL_SIZE = 40
GRID_WIDTH = 20
GRID_HEIGHT = 15
SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE + 80   # extra space for UI

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
RED = (220, 20, 60)
BLUE = (70, 130, 180)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)

# Game settings
INITIAL_SNAKE = [(GRID_WIDTH//2, GRID_HEIGHT//2)]
INITIAL_DIR = (1, 0)   # right
WRONG_LETTER_PENALTY = True  # Game over on wrong letter

# Word list for levels (simple, increasing difficulty)
WORD_LIST = [
    "CAT", "DOG", "FISH", "LION", "ZEBRA",
    "APPLE", "MOUSE", "TIGER", "RABBIT", "BUTTERFLY"
]

class Snake:
    def __init__(self, start_positions, start_dir):
        self.body = list(start_positions)   # list of (x, y) grid coordinates
        self.direction = start_dir
        self.grow_flag = False

    def head(self):
        return self.body[0]

    def move(self):
        head_x, head_y = self.head()
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        self.body.insert(0, new_head)
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False

    def grow(self):
        self.grow_flag = True

    def set_direction(self, new_dir):
        # Prevent reversing
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def check_self_collision(self):
        return self.head() in self.body[1:]

    def check_wall_collision(self):
        x, y = self.head()
        return x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT

    def draw(self, screen):
        for i, segment in enumerate(self.body):
            x, y = segment
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + 80, CELL_SIZE, CELL_SIZE)
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.ellipse(screen, color, rect)
            pygame.draw.ellipse(screen, BLACK, rect, 2)
        # Draw eyes on head
        head_x, head_y = self.body[0]
        eye_rect = pygame.Rect(head_x * CELL_SIZE + CELL_SIZE//4, head_y * CELL_SIZE + 80 + CELL_SIZE//4, 5, 5)
        pygame.draw.circle(screen, WHITE, eye_rect.center, 3)
        pygame.draw.circle(screen, BLACK, eye_rect.center, 1)


class Food:
    def __init__(self, pos, letter):
        self.pos = pos      # (grid_x, grid_y)
        self.letter = letter

    def draw(self, screen, font):
        x, y = self.pos
        center_x = x * CELL_SIZE + CELL_SIZE // 2
        center_y = y * CELL_SIZE + 80 + CELL_SIZE // 2
        pygame.draw.circle(screen, WHITE, (center_x, center_y), CELL_SIZE // 2 - 2)
        pygame.draw.circle(screen, BLACK, (center_x, center_y), CELL_SIZE // 2 - 2, 2)
        text_surf = font.render(self.letter, True, BLACK)
        text_rect = text_surf.get_rect(center=(center_x, center_y))
        screen.blit(text_surf, text_rect)


class WordWormGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Hungry Word Worm")
        self.font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 48)
        self.clock = pygame.time.Clock()
        
        # Speed setting (will be chosen before game starts)
        self.move_delay = 180   # default medium
        self.reset_game()

    def choose_speed(self):
        """Display speed selection menu, wait for 1,2,3 key and set self.move_delay."""
        self.screen.fill(WHITE)
        title = self.big_font.render("CHOOSE SPEED", True, GREEN)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        options = [
            "1 : Slow   (250 ms per move)",
            "2 : Medium (180 ms per move)",
            "3 : Fast   (100 ms per move)"
        ]
        y = 200
        for opt in options:
            text = self.font.render(opt, True, BLACK)
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, y))
            y += 50
        
        prompt = self.font.render("Press 1, 2 or 3", True, RED)
        self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, y + 30))
        
        pygame.display.flip()
        
        # Wait for valid key
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.move_delay = 250
                        return
                    elif event.key == pygame.K_2:
                        self.move_delay = 180
                        return
                    elif event.key == pygame.K_3:
                        self.move_delay = 100
                        return

    def reset_game(self):
        # Snake
        self.snake = Snake(INITIAL_SNAKE, INITIAL_DIR)
        # Word and level
        self.level = 0
        self.current_word = WORD_LIST[self.level % len(WORD_LIST)]
        self.next_letter_index = 0
        self.total_score = 0   # letters eaten across all words
        # Food lists
        self.foods = []
        self.generate_foods_for_word()
        # Movement timer
        self.last_move_time = 0
        self.game_over = False

    def generate_foods_for_word(self):
        """Place correct letters (one per character of current_word) and distractor letters (3-5) on free cells."""
        self.foods = []
        # Get all occupied positions (snake body)
        occupied = set(self.snake.body)

        # 1) Correct letters – one for each character in the target word
        correct_positions = []
        for letter in self.current_word:
            # Find a free random cell not already taken by snake or previous correct letters
            available = []
            for x in range(GRID_WIDTH):
                for y in range(GRID_HEIGHT):
                    if (x, y) not in occupied and (x, y) not in correct_positions:
                        available.append((x, y))
            if not available:
                # fallback: scan again ignoring previous correct positions (should not happen)
                available = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)
                             if (x, y) not in occupied]
            pos = random.choice(available)
            correct_positions.append(pos)
            self.foods.append(Food(pos, letter))
            occupied.add(pos)

        # 2) Distractor letters (3 to 5) – letters that are NOT in the target word
        unique_word_letters = set(self.current_word)
        alphabet = set(string.ascii_uppercase)
        valid_distractors = list(alphabet - unique_word_letters)
        if not valid_distractors:
            valid_distractors = ['X', 'Y', 'Z']  # fallback

        num_distractors = random.randint(3, 5)
        distractor_positions = []
        for _ in range(num_distractors):
            # Find free cell not occupied by snake or any existing food
            available = []
            for x in range(GRID_WIDTH):
                for y in range(GRID_HEIGHT):
                    if (x, y) not in occupied and (x, y) not in distractor_positions:
                        available.append((x, y))
            if not available:
                break
            pos = random.choice(available)
            distractor_positions.append(pos)
            letter = random.choice(valid_distractors)
            self.foods.append(Food(pos, letter))
            occupied.add(pos)

    def next_word(self):
        """Advance to next word, increase level, keep snake length, reset position."""
        self.level += 1
        # Get next word from list (wrap around)
        self.current_word = WORD_LIST[self.level % len(WORD_LIST)]
        self.next_letter_index = 0

        # Reset snake to initial length and position
        self.snake = Snake(INITIAL_SNAKE, INITIAL_DIR)

        # Regenerate all foods for the new word
        self.generate_foods_for_word()

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.snake.set_direction((0, -1))
        elif keys[pygame.K_DOWN]:
            self.snake.set_direction((0, 1))
        elif keys[pygame.K_LEFT]:
            self.snake.set_direction((-1, 0))
        elif keys[pygame.K_RIGHT]:
            self.snake.set_direction((1, 0))

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_move_time > self.move_delay:
            self.last_move_time = now
            self.snake.move()

            # Check collisions with food
            head_pos = self.snake.head()
            food_eaten = None
            for food in self.foods:
                if food.pos == head_pos:
                    food_eaten = food
                    break

            if food_eaten:
                # Is it the next required letter?
                required_letter = self.current_word[self.next_letter_index]
                if food_eaten.letter == required_letter:
                    # Correct letter eaten
                    self.snake.grow()
                    self.foods.remove(food_eaten)
                    self.next_letter_index += 1
                    self.total_score += 1

                    # Check if word is complete
                    if self.next_letter_index >= len(self.current_word):
                        self.next_word()
                else:
                    # Wrong letter – game over
                    self.game_over = True
                    return

            # Check self or wall collision
            if self.snake.check_self_collision() or self.snake.check_wall_collision():
                self.game_over = True
                return

    def draw(self):
        self.screen.fill(LIGHT_BLUE)

        # Draw grid lines
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 80), (x, SCREEN_HEIGHT))
        for y in range(80, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y))

        # Draw foods
        for food in self.foods:
            food.draw(self.screen, self.font)

        # Draw snake
        self.snake.draw(self.screen)

        # UI: target word, next letter highlight, score, level
        # Target word display
        word_display = f"Word: {self.current_word}"
        word_surf = self.font.render(word_display, True, BLACK)
        self.screen.blit(word_surf, (10, 10))

        # Next letter to eat (highlight)
        if self.next_letter_index < len(self.current_word):
            next_letter = self.current_word[self.next_letter_index]
            next_text = f"Eat next: {next_letter}"
            next_surf = self.font.render(next_text, True, RED)
            self.screen.blit(next_surf, (10, 45))
        else:
            completed_surf = self.font.render("Word complete! Next word incoming...", True, GREEN)
            self.screen.blit(completed_surf, (10, 45))

        # Score and level
        score_surf = self.font.render(f"Score: {self.total_score}", True, BLACK)
        self.screen.blit(score_surf, (SCREEN_WIDTH - 150, 10))
        level_surf = self.font.render(f"Level: {self.level+1}", True, BLACK)
        self.screen.blit(level_surf, (SCREEN_WIDTH - 150, 45))

        pygame.display.flip()

    def show_start_screen(self):
        self.screen.fill(WHITE)
        title = self.big_font.render("HUNGRY WORD WORM", True, GREEN)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 120))

        instructions = [
            "Eat letters in the correct order to spell the word!",
            "Avoid wrong letters and don't hit yourself/walls.",
            "",
            "Arrow Keys to move",
            "",
            "Press ANY KEY to start"
        ]
        y = 220
        for line in instructions:
            text = self.font.render(line, True, BLACK)
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, y))
            y += 40

        pygame.display.flip()
        self.wait_for_key()

    def show_game_over_screen(self):
        self.screen.fill(WHITE)
        game_over = self.big_font.render("GAME OVER", True, RED)
        self.screen.blit(game_over, (SCREEN_WIDTH//2 - game_over.get_width()//2, 150))

        score_text = self.font.render(f"Final Score: {self.total_score}", True, BLACK)
        self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, 250))

        restart_text = self.font.render("Press R to Restart or Q to Quit", True, BLACK)
        self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 350))

        pygame.display.flip()
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        waiting = False
                        return True
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
        return False

    def wait_for_key(self):
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    waiting = False

    def run(self):
        # First, let the player choose the speed
        self.choose_speed()
        # Then show the start screen
        self.show_start_screen()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            if not self.game_over:
                self.handle_input()
                self.update()
                self.draw()
            else:
                self.show_game_over_screen()
                # After restart, game_over is reset, continue
                self.game_over = False
                self.draw()

            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = WordWormGame()
    game.run()