# Gomoku

A simple Gomoku (five in a row) game for Python and pygame. Play against a
rule-based bot or against a second person on the same computer.

## Requirements

- Python 3
- pygame

```
pip install pygame
```

## Run

```
python main.py
```

## How to play

- Black moves first. Click an intersection to place a stone (left click only).
- The first player to get five stones in a row (horizontal, vertical or
  diagonal) wins.
- If neither player can make five in a row anymore, the game is a draw.

Buttons on the left:

- **Bot: ON/OFF** - play against the bot or against another person
- **Bot: White/Black** - choose which color the bot plays
- **New game** - reset the board and start over

## Project structure

| File       | Purpose                                              |
|------------|------------------------------------------------------|
| `main.py`  | Window, drawing, mouse input and game loop           |
| `board.py` | Game rules (`GRID_SIZE`, `WIN_LENGTH`, win check)    |
| `bot.py`   | Rule-based bot and draw detection                    |

## The bot

For every candidate move the bot scores its own line potential and the
opponent's threats, then plays the best move. It always takes an immediate
win and always blocks an immediate loss. Moves with almost equal scores are
picked at random, so it doesn't play the same game every time.

The bot only looks one move ahead, so it can be beaten with a double threat
(a fork).

## Configuration

`GRID_SIZE` and `WIN_LENGTH` in `board.py` can be changed to play on a
different board size or with a different winning length. The board keeps the
same size on screen and the grid scales with it. Restart the game after
changing them.
