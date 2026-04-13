import pygame
import json
import random
import sys

# ------------------------- Settings -------------------------
WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)
GREEN = (50, 200, 50)
RED = (220, 50, 50)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER = (100, 160, 210)

# ------------------------- Helper Functions -------------------------
def load_questions(filename="questions.json"):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # Convert to list of question dicts for easier handling
        questions = []
        for q_num in sorted(data.keys(), key=int):
            q = data[q_num]
            questions.append({
                "question": q["question"],
                "correct": q["correct"],
                "incorrect": q["incorrect"]
            })
        return questions
    except FileNotFoundError:
        print(f"Error: {filename} not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: {filename} is not valid JSON.")
        return []

def draw_text(surface, text, font, color, x, y, center=True):
    text_surf = font.render(text, True, color)
    text_rect = text_surf.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surf, text_rect)
    return text_rect

def draw_button(surface, rect, text, font, base_color, hover_color, mouse_pos):
    color = hover_color if rect.collidepoint(mouse_pos) else base_color
    pygame.draw.rect(surface, color, rect, border_radius=10)
    pygame.draw.rect(surface, BLACK, rect, 2, border_radius=10)
    draw_text(surface, text, font, BLACK, rect.centerx, rect.centery)

# ------------------------- Main Game -------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz Game")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 28)

    questions = load_questions()
    if not questions:
        print("No questions loaded. Exiting.")
        pygame.quit()
        sys.exit()

    current_q_index = 0
    score = 0
    total_questions = len(questions)

    # Game state
    state = "question"  # "question", "feedback_correct", "feedback_incorrect"
    feedback_timer = 0
    selected_answer = None
    correct_answer = None

    # Prepare answer choices for current question
    def prepare_choices(index):
        q = questions[index]
        choices = q["incorrect"] + [q["correct"]]
        random.shuffle(choices)
        return choices, q["correct"]

    choices, correct = prepare_choices(current_q_index)
    correct_answer = correct

    # Button rectangles (will be positioned dynamically)
    answer_rects = []

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if state == "question":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for i, rect in enumerate(answer_rects):
                        if rect.collidepoint(mouse_pos):
                            selected_answer = choices[i]
                            if selected_answer == correct_answer:
                                score += 1
                                state = "feedback_correct"
                            else:
                                state = "feedback_incorrect"
                            feedback_timer = 120  # ~2 seconds at 60 FPS
                            break

            elif state in ("feedback_correct", "feedback_incorrect"):
                if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                    # Advance to next question on click or key press
                    if current_q_index + 1 < total_questions:
                        current_q_index += 1
                        choices, correct = prepare_choices(current_q_index)
                        correct_answer = correct
                        state = "question"
                        selected_answer = None
                    else:
                        # Game finished
                        state = "finished"

        # Update feedback timer
        if state in ("feedback_correct", "feedback_incorrect"):
            feedback_timer -= 1
            if feedback_timer <= 0:
                if current_q_index + 1 < total_questions:
                    current_q_index += 1
                    choices, correct = prepare_choices(current_q_index)
                    correct_answer = correct
                    state = "question"
                    selected_answer = None
                else:
                    state = "finished"

        # Draw
        screen.fill(WHITE)

        # Header with score and progress
        draw_text(screen, f"Question {current_q_index+1}/{total_questions}", small_font, DARK_GRAY, WIDTH//2, 30)
        draw_text(screen, f"Score: {score}", small_font, DARK_GRAY, WIDTH-100, 30)

        if state != "finished":
            # Question text
            q_text = questions[current_q_index]["question"]
            # Wrap text if too long
            words = q_text.split()
            lines = []
            current_line = ""
            for word in words:
                test_line = current_line + " " + word if current_line else word
                if font.size(test_line)[0] < WIDTH - 100:
                    current_line = test_line
                else:
                    lines.append(current_line)
                    current_line = word
            if current_line:
                lines.append(current_line)

            y_offset = 100
            for line in lines:
                draw_text(screen, line, font, BLACK, WIDTH//2, y_offset)
                y_offset += 40

            # Answer buttons (only in question state, but we can still draw them greyed out in feedback)
            answer_rects = []
            button_width = 300
            button_height = 60
            start_y = 250
            spacing = 80

            for i, choice in enumerate(choices):
                rect = pygame.Rect(WIDTH//2 - button_width//2, start_y + i*spacing, button_width, button_height)
                answer_rects.append(rect)

                if state == "question":
                    draw_button(screen, rect, choice, small_font, BUTTON_COLOR, BUTTON_HOVER, mouse_pos)
                else:
                    # In feedback state, show which was correct and which was selected
                    if choice == correct_answer:
                        color = GREEN
                    elif choice == selected_answer and choice != correct_answer:
                        color = RED
                    else:
                        color = GRAY
                    pygame.draw.rect(screen, color, rect, border_radius=10)
                    pygame.draw.rect(screen, BLACK, rect, 2, border_radius=10)
                    draw_text(screen, choice, small_font, BLACK, rect.centerx, rect.centery)

            # Feedback message
            if state == "feedback_correct":
                draw_text(screen, "Correct! Well done!", font, GREEN, WIDTH//2, HEIGHT-80)
            elif state == "feedback_incorrect":
                draw_text(screen, f"Incorrect. The correct answer is: {correct_answer}", small_font, RED, WIDTH//2, HEIGHT-80)

        else:
            # Finished screen
            draw_text(screen, "Quiz Complete!", font, BLACK, WIDTH//2, HEIGHT//2 - 50)
            draw_text(screen, f"Your Score: {score}/{total_questions}", font, BLACK, WIDTH//2, HEIGHT//2)
            draw_text(screen, "Press any key or click to exit", small_font, DARK_GRAY, WIDTH//2, HEIGHT//2 + 60)
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    running = False

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()