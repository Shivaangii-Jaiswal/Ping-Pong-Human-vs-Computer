import random
from enum import Enum

class Difficulty(Enum):
    EASY = 1
    MEDIUM = 2
    HARD = 3

# AI parameters for different difficulty levels
AI_SETTINGS = {
    Difficulty.EASY: {"reaction": 0.28, "max_speed": 420.0, "jitter": 14, "aim_bias": 0.35},
    Difficulty.MEDIUM: {"reaction": 0.18, "max_speed": 540.0, "jitter": 8, "aim_bias": 0.15},
    Difficulty.HARD: {"reaction": 0.10, "max_speed": 680.0, "jitter": 0, "aim_bias": 0.00},
}

def predict_y_position(ball, target_x, screen_h):
    # predict where ball will be when it reaches target_x
    vx, vy = ball.vel.x, ball.vel.y
    if vx == 0:
        return ball.rect.centery

    dx = target_x - ball.rect.centerx
    if (dx > 0 and vx <= 0) or (dx < 0 and vx >= 0):
        return ball.rect.centery

    t = dx / vx
    y_no_bounce = ball.rect.centery + vy * t

    period = 2 * screen_h
    y_mod = y_no_bounce % period
    if y_mod < 0:
        y_mod += period
    return int(y_mod if y_mod <= screen_h else period - y_mod)

def calculate_ai_move(ball, paddle, difficulty, screen_h):
    settings = AI_SETTINGS[difficulty]
    target_x = paddle.rect.left
    predicted_y = predict_y_position(ball, target_x, screen_h)
    
    aim = int(predicted_y * (1.0 - settings["aim_bias"]) + paddle.rect.centery * settings["aim_bias"])
    
    if settings["jitter"]:
        aim += random.randint(-int(settings["jitter"]), int(settings["jitter"]))
    
    diff = aim - paddle.rect.centery
    desired = max(-settings["max_speed"], min(settings["max_speed"], diff))
    velocity = desired / max(settings["reaction"], 1e-3)
    
    return max(-settings["max_speed"], min(settings["max_speed"], velocity))
