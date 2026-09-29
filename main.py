import pygame
import sys

from board import check_win, GRID_SIZE
from bot import get_bot_move, is_draw

pygame.init()

width, height = 1920, 1000
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Gomoku")

white = (255, 255, 255)
black = (0, 0, 0)
bg_color = (200, 200, 255)

radius = 20
gap = 60
turn = True  # True = Black to move, False = White to move
circles_black = []
circles_white = []

occupied_set = set()
free_set = set((i, j) for i in range(GRID_SIZE) for j in range(GRID_SIZE))

black_set = set()
white_set = set()

winner = None  # None = game running, 'Draw' = tied, otherwise 'Black' / 'White'
last_move = None  # (px, py) of the most recently placed stone, for highlighting

BOT_PLAYS_WHITE = True  # bot plays White, human plays Black

font = pygame.font.SysFont(None, 60)

clock = pygame.time.Clock()


def place_stone(i, j, is_black):
    """Places a stone at grid position (i, j), updates all sets/lists,
    checks for a win and switches the turn. Used for both human and
    bot moves."""
    global turn, winner, last_move

    assert (i, j) not in occupied_set, f"Cell {(i, j)} is already occupied!"

    px = 480 + i * gap
    py = 130 + j * gap
    color = black if is_black else white

    last_move = (px, py)

    if is_black:
        circles_black.append((px, py, color))
        black_set.add((i, j))
        if check_win(i, j, black_set):
            winner = 'Black'
            print(f"[game] Black wins! Winning stone at grid ({i}, {j})")
    else:
        circles_white.append((px, py, color))
        white_set.add((i, j))
        if check_win(i, j, white_set):
            winner = 'White'
            print(f"[game] White wins! Winning stone at grid ({i}, {j})")

    occupied_set.add((i, j))
    free_set.remove((i, j))

    if winner is None and is_draw(occupied_set, black_set, white_set):
        winner = 'Draw'
        print("[game] Draw - no player can reach 5 in a row anymore")

    if winner is not None:
        return  # don't switch turn if the game is over

    turn = not turn


def get_hovered_cell(mouse_pos):
    """Returns the grid cell (i, j) closest to the mouse position, or None
    if the mouse isn't close enough to any cell (or the cell is occupied).
    Uses rounding to the nearest grid intersection instead of scanning all
    225 cells, since the grid is evenly spaced.
    """
    mouse_x, mouse_y = mouse_pos

    i = round((mouse_x - 480) / gap)
    j = round((mouse_y - 130) / gap)

    if i < 0 or i >= GRID_SIZE or j < 0 or j >= GRID_SIZE:
        return None

    px = 480 + i * gap
    py = 130 + j * gap

    if (mouse_x - px) ** 2 + (mouse_y - py) ** 2 > radius ** 2:
        return None  # mouse is close to this intersection, but not close enough

    if (i, j) in occupied_set:
        return None

    return i, j


def draw_board():
    """Draws the current game state (grid, stones, last-move highlight,
    hover preview, winner overlay) and flips the display. Pulled out into
    its own function so it can be called on demand - e.g. right after the
    human's move, to render it immediately before the (potentially slow)
    bot calculation starts, instead of only picking it up on the next loop
    iteration."""
    screen.fill(bg_color)

    for px in range(0, GRID_SIZE * gap, gap):
        pygame.draw.line(screen, black, (px + 480, 130), (px + 480, 970), 3)

    for py in range(0, GRID_SIZE * gap, gap):
        pygame.draw.line(screen, black, (480, py + 130), (1320, py + 130), 3)

    for px, py, color in circles_white:
        pygame.draw.circle(screen, color, (px, py), radius)
    for px, py, color in circles_black:
        pygame.draw.circle(screen, color, (px, py), radius)

    # hover preview - only while it's the human's turn and the game is running
    is_human_turn = winner is None and not (BOT_PLAYS_WHITE and not turn)
    if is_human_turn:
        hovered = get_hovered_cell(pygame.mouse.get_pos())
        if hovered is not None:
            i, j = hovered
            px = 480 + i * gap
            py = 130 + j * gap
            preview_color = black if turn else white

            # circles with alpha need their own surface - drawing directly
            # onto `screen` with a color tuple ignores transparency
            preview_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(preview_surface, (*preview_color, 120), (radius, radius), radius)
            screen.blit(preview_surface, (px - radius, py - radius))

    # highlight the most recently placed stone
    if last_move is not None:
        last_px, last_py = last_move
        pygame.draw.circle(screen, (255, 0, 0), (last_px, last_py), radius, 3)

    # winner overlay
    if winner is not None:
        box_width, box_height = 400, 150
        box_x = width // 2 - box_width // 2
        box_y = height // 2 - box_height // 2
        pygame.draw.rect(screen, white, (box_x, box_y, box_width, box_height))
        pygame.draw.rect(screen, black, (box_x, box_y, box_width, box_height), 3)
        text_str = "It's a draw!" if winner == 'Draw' else f"{winner} wins!"
        text = font.render(text_str, True, black)
        text_rect = text.get_rect(center=(width // 2, height // 2))
        screen.blit(text, text_rect)

    pygame.display.flip()


running = True
while running:
    draw_board()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and winner is None:
            # only react if it's currently the human's turn
            if BOT_PLAYS_WHITE and not turn:
                continue

            clicked = get_hovered_cell(event.pos)
            if clicked is not None:
                i, j = clicked
                place_stone(i, j, is_black=turn)
                draw_board()  # render the human's stone immediately,
                              # before the (slow) bot calculation below

    # bot move: runs outside the event loop, since it's not tied to a click
    if winner is None and BOT_PLAYS_WHITE and not turn:
        bot_i, bot_j = get_bot_move(white_set, black_set, occupied_set)
        place_stone(bot_i, bot_j, is_black=False)

    clock.tick(60)

pygame.quit()
sys.exit()