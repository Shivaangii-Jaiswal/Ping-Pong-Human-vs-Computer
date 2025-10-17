import random
import pygame
from config import *
from ai_logic import Difficulty, calculate_ai_move
from game_objects import Paddle, Ball, create_ball, handle_paddle_collision

# draws a vertical gradient background
def draw_gradient(surface, top_color, bottom_color):
    h = surface.get_height()
    w = surface.get_width()
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_color[0] * (1 - t) + bottom_color[0] * t)
        g = int(top_color[1] * (1 - t) + bottom_color[1] * t)
        b = int(top_color[2] * (1 - t) + bottom_color[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (w, y))

def draw_net(surface):
    x = SCREEN_WIDTH // 2
    y = 0
    while y < SCREEN_HEIGHT:
        pygame.draw.line(surface, PASTEL_PURPLE, (x, y), (x, min(y + 18, SCREEN_HEIGHT)), 4)
        y += 34

def get_help_text(font, cpu_on, diff):
    labels = {Difficulty.EASY: "Easy", Difficulty.MEDIUM: "Medium", Difficulty.HARD: "Hard"}
    lines = [
        "P1: W / S",
        f"P2: ↑ / ↓   (C: CPU {'ON' if cpu_on else 'OFF'})",
        f"AI Difficulty: {labels[diff]}  (1/2/3 to switch)  —  Hard shrinks P1 paddle",
        "Space: Pause   R: Reset   Esc: Quit",
    ]
    return [font.render(s, True, PURPLE_DARK) for s in lines]

def update_paddle_size(paddle, difficulty):
    cy = paddle.rect.centery
    h = PADDLE_H_HARD if difficulty == Difficulty.HARD else PADDLE_H_DEFAULT
    paddle.rect.height = h
    paddle.rect.y = int(cy - h / 2)
    paddle.rect.y = max(0, min(paddle.rect.y, SCREEN_HEIGHT - h))

def main():
    pygame.init()
    pygame.display.set_caption("Pong")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    try:
        big_font = pygame.font.SysFont(FONT_NAME, 46)
        mid_font = pygame.font.SysFont(FONT_NAME, 28)
        small_font = pygame.font.SysFont(FONT_NAME, 20)
    except:
        big_font = pygame.font.Font(None, 46)
        mid_font = pygame.font.Font(None, 28)
        small_font = pygame.font.Font(None, 20)

    p1 = Paddle(pygame.Rect(PADDLE_MARGIN, (SCREEN_HEIGHT - PADDLE_H_DEFAULT) // 2, PADDLE_W, PADDLE_H_DEFAULT))
    p2 = Paddle(pygame.Rect(SCREEN_WIDTH - PADDLE_MARGIN - PADDLE_W, 
                            (SCREEN_HEIGHT - PADDLE_H_DEFAULT) // 2, 
                            PADDLE_W, PADDLE_H_DEFAULT))

    ball = create_ball(SCREEN_WIDTH, SCREEN_HEIGHT, BALL_SIZE, BALL_SPEED_START, random.choice([True, False]))
    score_left = 0
    score_right = 0

    paused = False
    countdown = True
    countdown_time = 3.0
    need_reset = False
    last_left = False

    cpu_mode = True
    difficulty = Difficulty.MEDIUM
    update_paddle_size(p1, difficulty)
    help_text = get_help_text(small_font, cpu_mode, difficulty)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE:
                    paused = not paused

                elif event.key == pygame.K_r:
                    score_left = 0
                    score_right = 0
                    p1.rect.size = (PADDLE_W, PADDLE_H_DEFAULT)
                    p2.rect.size = (PADDLE_W, PADDLE_H_DEFAULT)
                    p1.rect.centery = SCREEN_HEIGHT // 2
                    p2.rect.centery = SCREEN_HEIGHT // 2
                    update_paddle_size(p1, difficulty)
                    ball = create_ball(SCREEN_WIDTH, SCREEN_HEIGHT, BALL_SIZE, BALL_SPEED_START, random.choice([True, False]))
                    paused = False
                    countdown = True
                    countdown_time = 3.0

                elif event.key == pygame.K_c:
                    cpu_mode = not cpu_mode
                    help_text = get_help_text(small_font, cpu_mode, difficulty)

                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    difficulty = {pygame.K_1: Difficulty.EASY,
                                 pygame.K_2: Difficulty.MEDIUM,
                                 pygame.K_3: Difficulty.HARD}[event.key]
                    update_paddle_size(p1, difficulty)
                    help_text = get_help_text(small_font, cpu_mode, difficulty)

        keys = pygame.key.get_pressed()

        # player 1 movement
        p1.vy = (-PADDLE_SPEED if keys[pygame.K_w] else 0.0) + (PADDLE_SPEED if keys[pygame.K_s] else 0.0)

        # player 2 movement (manual or CPU)
        if keys[pygame.K_UP] or keys[pygame.K_DOWN]:
            p2.vy = (-PADDLE_SPEED if keys[pygame.K_UP] else 0.0) + (PADDLE_SPEED if keys[pygame.K_DOWN] else 0.0)
        elif cpu_mode and not paused and not countdown:
            p2.vy = calculate_ai_move(ball, p2, difficulty, SCREEN_HEIGHT)
        else:
            p2.vy = 0.0

        if not paused:
            if countdown:
                countdown_time -= dt
                if countdown_time <= 0:
                    countdown = False
            else:
                p1.rect.y = int(max(0, min(p1.rect.y + p1.vy * dt, SCREEN_HEIGHT - p1.rect.height)))
                p2.rect.y = int(max(0, min(p2.rect.y + p2.vy * dt, SCREEN_HEIGHT - p2.rect.height)))

                ball.rect.x += int(ball.vel.x * dt)
                ball.rect.y += int(ball.vel.y * dt)

                if ball.rect.top <= 0:
                    ball.rect.top = 0
                    ball.vel.y *= -1
                elif ball.rect.bottom >= SCREEN_HEIGHT:
                    ball.rect.bottom = SCREEN_HEIGHT
                    ball.vel.y *= -1

                if ball.rect.right < 0:
                    score_right += 1
                    last_left = False
                    need_reset = True
                elif ball.rect.left > SCREEN_WIDTH:
                    score_left += 1
                    last_left = True
                    need_reset = True

                if ball.rect.colliderect(p1.rect) and ball.vel.x < 0:
                    handle_paddle_collision(ball, p1.rect, True, p1.rect.height, BALL_SPIN_FACTOR, BALL_SPEED_INC_PER_HIT, BALL_SPEED_MAX)
                if ball.rect.colliderect(p2.rect) and ball.vel.x > 0:
                    handle_paddle_collision(ball, p2.rect, False, p2.rect.height, BALL_SPIN_FACTOR, BALL_SPEED_INC_PER_HIT, BALL_SPEED_MAX)

        if need_reset:
            if score_left >= WIN_SCORE or score_right >= WIN_SCORE:
                paused = True
            ball = create_ball(SCREEN_WIDTH, SCREEN_HEIGHT, BALL_SIZE, BALL_SPEED_START, not last_left)
            countdown = True
            countdown_time = 2.0
            need_reset = False

        draw_gradient(screen, GRADIENT_TOP, GRADIENT_BOTTOM)
        draw_net(screen)

        pygame.draw.rect(screen, PASTEL_PINK, p1.rect, border_radius=6)
        pygame.draw.rect(screen, PASTEL_BLUE, p2.rect, border_radius=6)
        pygame.draw.rect(screen, PURPLE_DARK, ball.rect, border_radius=3)

        left_label = small_font.render("USER", True, PURPLE_DARK)
        right_label = small_font.render("CPU" if cpu_mode else "USER", True, PURPLE_DARK)
        screen.blit(left_label, (SCREEN_WIDTH // 2 - 120, 15))
        screen.blit(right_label, (SCREEN_WIDTH // 2 + 75, 15))

        score_text = big_font.render(f"{score_left}       {score_right}", True, PURPLE_DARK)
        screen.blit(score_text, score_text.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        y_pos = SCREEN_HEIGHT - 24 * len(help_text) - 12
        for line in help_text:
            screen.blit(line, (16, y_pos))
            y_pos += 24

        if paused and (score_left >= WIN_SCORE or score_right >= WIN_SCORE):
            winner = "Player 1" if score_left > score_right else ("CPU" if cpu_mode else "Player 2")
            win_text = big_font.render(f"{winner} wins!", True, PURPLE_DARK)
            hint = mid_font.render("Press R to restart • Esc to quit", True, COLOR_DIM)
            screen.blit(win_text, win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)))
            screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24)))
        elif paused:
            pause_text = big_font.render("Paused", True, PURPLE_DARK)
            hint = mid_font.render("Space to resume", True, COLOR_DIM)
            screen.blit(pause_text, pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
            screen.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)))
        elif countdown:
            secs = max(1, int(countdown_time) + 1)
            countdown_text = big_font.render(str(secs), True, PURPLE_DARK)
            screen.blit(countdown_text, countdown_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
