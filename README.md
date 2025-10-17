# Pong Game

Classic Pong game built with Python and Pygame. Play against a friend or challenge the CPU!

## Features

- Player vs CPU or 2-player mode
- 3 difficulty levels (Easy/Medium/Hard)
- AI uses trajectory prediction to track the ball
- Hard mode shrinks your paddle for extra challenge
- Ball spin based on paddle hit location
- First to 7 wins

## Requirements

```bash
pip install pygame
```

## How to Run

```bash
python test.py
```

## Controls

**Player 1:** W/S to move  
**Player 2:** ↑/↓ to move

**Game:**
- C - Toggle CPU on/off
- 1/2/3 - Change difficulty
- Space - Pause
- R - Reset
- Esc - Quit

## Files

- `test.py` - Main game loop
- `config.py` - Game settings
- `ai_logic.py` - AI behavior
- `game_objects.py` - Paddle and Ball classes

