import pygame
import sys
import cv2
import config
from hand_tracker import HandTracker
from game_manager import GameManager

def load_assets():
    """Load and scale all game images."""
    assets = {}
    # Background
    try:
        bg = pygame.image.load('assets/images/background.jpg')
        assets['background'] = pygame.transform.scale(bg, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    except:
        print("Warning: background.jpg not found, using solid color.")
        assets['background'] = None

    # Fruits
    for fruit in ['melon', 'orange', 'pomegranate', 'guava']:
        try:
            img = pygame.image.load(f'assets/images/{fruit}.png')
            assets[fruit] = pygame.transform.scale(img, (60, 60))
            half_img = pygame.image.load(f'assets/images/half_{fruit}.png')
            assets[f'half_{fruit}'] = pygame.transform.scale(half_img, (60, 60))
        except Exception as e:
            print(f"Warning: Could not load {fruit} images: {e}")
            # Create placeholder surface
            surf = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 100, 0), (30, 30), 30)
            assets[fruit] = surf
            assets[f'half_{fruit}'] = surf

    # Bomb
    try:
        bomb_img = pygame.image.load('assets/images/bomb.png')
        assets['bomb'] = pygame.transform.scale(bomb_img, (60, 60))
    except:
        surf = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(surf, (50, 50, 50), (30, 30), 30)
        assets['bomb'] = surf

    # Explosion
    try:
        exp_img = pygame.image.load('assets/images/explosion.png')
        assets['explosion'] = pygame.transform.scale(exp_img, (80, 80))
    except:
        assets['explosion'] = None

    # Lives icons
    try:
        red = pygame.image.load('assets/images/red_lives.png')
        white = pygame.image.load('assets/images/white_lives.png')
        assets['red_lives'] = pygame.transform.scale(red, (30, 30))
        assets['white_lives'] = pygame.transform.scale(white, (30, 30))
    except:
        red_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(red_surf, (200, 0, 0), (15, 15), 15)
        white_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(white_surf, (255, 255, 255), (15, 15), 15)
        assets['red_lives'] = red_surf
        assets['white_lives'] = white_surf

    return assets

def main():
    pygame.init()
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
    pygame.display.set_caption("Hand Fruit Ninja")
    clock = pygame.time.Clock()

    # Load assets
    assets = load_assets()

    # Initialize game and hand tracker
    game = GameManager(screen, assets)
    tracker = HandTracker()

    # Cursor smoothing variables
    cursor_x, cursor_y = config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2
    hand_detected = False
    detection_lost_time = 0

    running = True
    while running:
        dt = clock.tick(config.FPS)  # milliseconds since last frame

        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    if game.started and not game.game_over:
                        game.paused = not game.paused
                elif event.key == pygame.K_r:
                    game.start()
                elif event.key == pygame.K_s:
                    # Simulate hand detection (for testing)
                    hand_detected = True
                    if not game.started:
                        game.start()
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    game.fruit_speed = min(15.0, game.fruit_speed + 0.5)
                    print(f"Fruit speed: {game.fruit_speed:.1f}")
                elif event.key == pygame.K_MINUS:
                    game.fruit_speed = max(1.0, game.fruit_speed - 0.5)
                    print(f"Fruit speed: {game.fruit_speed:.1f}")
                elif event.key == pygame.K_UP:
                    game.spawn_interval = max(200, game.spawn_interval - 50)
                    print(f"Spawn interval: {game.spawn_interval} ms")
                elif event.key == pygame.K_DOWN:
                    game.spawn_interval = min(3000, game.spawn_interval + 50)
                    print(f"Spawn interval: {game.spawn_interval} ms")
                # Sensitivity controls
                elif event.key == pygame.K_LEFTBRACKET:
                    config.HAND_SENSITIVITY = max(0.2, config.HAND_SENSITIVITY - 0.1)
                    print(f"Hand sensitivity: {config.HAND_SENSITIVITY:.1f}")
                elif event.key == pygame.K_RIGHTBRACKET:
                    config.HAND_SENSITIVITY = min(3.0, config.HAND_SENSITIVITY + 0.1)
                    print(f"Hand sensitivity: {config.HAND_SENSITIVITY:.1f}")

        # --- Hand tracking ---
        frame, landmarks = tracker.get_frame_and_landmarks()
        if landmarks is not None:
            hand_x, hand_y = tracker.get_index_tip_normalized(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
            if hand_x is not None:
                hand_detected = True
                detection_lost_time = 0

                # Convert normalized (0-1) to screen coordinates
                raw_target_x = hand_x * config.SCREEN_WIDTH
                raw_target_y = hand_y * config.SCREEN_HEIGHT

                # Apply sensitivity scaling (centered)
                center_x = config.SCREEN_WIDTH / 2
                center_y = config.SCREEN_HEIGHT / 2
                target_x = center_x + (raw_target_x - center_x) * config.HAND_SENSITIVITY
                target_y = center_y + (raw_target_y - center_y) * config.HAND_SENSITIVITY

                # Smooth interpolation (lerp)
                cursor_x += (target_x - cursor_x) * config.HAND_SMOOTHING
                cursor_y += (target_y - cursor_y) * config.HAND_SMOOTHING

                # Clamp to screen bounds with margin
                margin = config.CURSOR_RADIUS + 5
                cursor_x = max(margin, min(config.SCREEN_WIDTH - margin, cursor_x))
                cursor_y = max(margin, min(config.SCREEN_HEIGHT - margin, cursor_y))

                # Start game on first hand detection
                if not game.started:
                    game.start()

                # Check for slicing
                game.check_slice(cursor_x, cursor_y)
            else:
                hand_detected = False
        else:
            hand_detected = False

        # Handle hand lost (optional: could pause after timeout)
        if not hand_detected and game.started and not game.paused and not game.game_over:
            detection_lost_time += dt
            # No automatic action, just tracking

        # --- Game update ---
        if game.started and not game.paused and not game.game_over:
            game.update(dt)

        # --- Drawing ---
        game.draw()

        # Draw hand cursor if hand is detected (or simulated)
        if hand_detected or (game.started and not game.game_over and not game.paused):
            # Outer glow
            glow_surf = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*config.COLOR_CURSOR, 80), (40, 40), config.CURSOR_RADIUS + 5)
            screen.blit(glow_surf, (int(cursor_x) - 40, int(cursor_y) - 40))
            # Main cursor circle
            pygame.draw.circle(screen, config.COLOR_CURSOR, (int(cursor_x), int(cursor_y)), config.CURSOR_RADIUS, 2)
            # Inner dot
            pygame.draw.circle(screen, (255, 255, 255), (int(cursor_x), int(cursor_y)), 4)

        # Webcam preview (top‑right corner)
        if frame is not None:
            # Convert OpenCV BGR to Pygame RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_surf = pygame.image.frombuffer(frame_rgb.tobytes(), frame_rgb.shape[1::-1], "RGB")
            small_frame = pygame.transform.scale(frame_surf, (160, 120))
            screen.blit(small_frame, (config.SCREEN_WIDTH - 170, 10))
            # Border (green when hand detected)
            border_color = (0, 255, 0) if hand_detected else (100, 100, 100)
            pygame.draw.rect(screen, border_color, (config.SCREEN_WIDTH - 170, 10, 160, 120), 2)

        pygame.display.flip()

    # Cleanup
    tracker.release()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()