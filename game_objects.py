import random
from dataclasses import dataclass
import pygame

@dataclass
class Paddle:
    rect: pygame.Rect
    vy: float = 0.0

@dataclass
class Ball:
    rect: pygame.Rect
    vel: pygame.Vector2

def create_ball(screen_w, screen_h, ball_size, speed, serving_left):
    angle = random.uniform(-0.6, 0.6)
    direction = -1 if serving_left else 1
    velocity = pygame.Vector2(direction, angle).normalize() * speed
    rect = pygame.Rect(0, 0, ball_size, ball_size)
    rect.center = (screen_w // 2, screen_h // 2)
    return Ball(rect=rect, vel=velocity)

def handle_paddle_collision(ball, paddle_rect, is_left, paddle_h, spin_factor, speed_inc, max_speed):
    # calculate offset from center of paddle for spin effect
    offset = (ball.rect.centery - paddle_rect.centery) / (paddle_h / 2)
    offset = max(-1.0, min(1.0, offset))

    ball.vel.x *= -1
    ball.vel.y += offset * spin_factor * 60

    if is_left:
        ball.rect.left = paddle_rect.right
    else:
        ball.rect.right = paddle_rect.left

    current_speed = ball.vel.length()
    new_speed = min(current_speed + speed_inc, max_speed)
    if current_speed == 0:
        ball.vel = pygame.Vector2(random.choice([-1, 1]), random.uniform(-0.5, 0.5))
    ball.vel = ball.vel.normalize() * new_speed
