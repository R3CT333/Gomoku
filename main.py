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
bg_color = (92, 64, 42)  # dark wood brown, the table the board sits on
board_color = (222, 184, 135)  # lighter wood tone for the board itself
text_light = (245, 235, 215)  # cream, readable on the dark background

# The board always renders at the same total pixel size, no matter how many
# cells GRID_SIZE has - gap (cell spacing) and radius (stone size) are
# derived from that fixed size instead of being fixed themselves. More
# cells -> smaller gap/radius (tighter grid), fewer cells -> larger
# gap/radius (bigger stones), while the board as a whole stays the same size.
TARGET_BOARD_PIXEL_SIZE = 840  # matches the original 15x15 look (14 * 60)
gap = TARGET_BOARD_PIXEL_SIZE / (GRID_SIZE - 1)
radius = max(3, round(gap / 3))  # keep the original 20/60 stone-to-gap ratio

BOARD_LEFT = 480
BOARD_TOP = 130
BOARD_PIXEL_SIZE = TARGET_BOARD_PIXEL_SIZE
BOARD_RIGHT = BOARD_LEFT + BOARD_PIXEL_SIZE
BOARD_BOTTOM = BOARD_TOP + BOARD_PIXEL_SIZE
BOARD_MARGIN = 25  # extra wood panel around the grid

# game-over box to the right of the board, with its own "New game" button
banner_rect = pygame.Rect(0, 0, 500, 190)
banner_rect.center = ((BOARD_RIGHT + BOARD_MARGIN + width) // 2, BOARD_TOP + BOARD_PIXEL_SIZE // 2)
banner_button_rect = pygame.Rect(0, 0, 250, 60)
banner_button_rect.center = (banner_rect.centerx, banner_rect.centery + 45)


def grid_to_px(i, j):
    """Converts a grid coordinate (i, j) to pixel coordinates (px, py).
    Rounded to whole pixels since `gap` isn't necessarily a whole number
    once it's derived from TARGET_BOARD_PIXEL_SIZE / (GRID_SIZE - 1)."""
    return round(BOARD_LEFT + i * gap), round(BOARD_TOP + j * gap)

circles_black = []
circles_white = []
occupied_set = set()
free_set = set()
black_set = set()
white_set = set()

turn = True  # True = Black to move, False = White to move
winner = None  # None = game running, 'Draw' = tied, otherwise 'Black' / 'White'
last_move = None  # (px, py) of the most recently placed stone, for highlighting

# bot settings - can be toggled at runtime via the buttons below
BOT_ENABLED = True
BOT_PLAYS_WHITE = True

bot_button_rect = pygame.Rect(30, 30, 250, 60)
bot_color_button_rect = pygame.Rect(30, 100, 250, 60)
reset_button_rect = pygame.Rect(30, 170, 250, 60)

font = pygame.font.SysFont(None, 60)
title_font = pygame.font.SysFont(None, 90)
status_font = pygame.font.SysFont(None, 46)
banner_font = pygame.font.SysFont(None, 80)

clock = pygame.time.Clock()


def reset_game():
    """Resets all game state back to a fresh, empty board. Used both for
    the initial setup and whenever the "Play again" button is clicked -
    bot settings (BOT_ENABLED, BOT_PLAYS_WHITE) are intentionally left
    untouched, since those are just settings, not game state."""
    global turn, winner, last_move

    circles_black.clear()
    circles_white.clear()
    occupied_set.clear()
    free_set.clear()
    free_set.update((i, j) for i in range(GRID_SIZE) for j in range(GRID_SIZE))
    black_set.clear()
    white_set.clear()

    turn = True
    winner = None
    last_move = None


def is_bot_turn():
    """Whether it's currently the bot's turn to move, given the current
    BOT_ENABLED/BOT_PLAYS_WHITE settings and whose turn it is."""
    if not BOT_ENABLED:
        return False
    return (BOT_PLAYS_WHITE and not turn) or (not BOT_PLAYS_WHITE and turn)


def place_stone(i, j, is_black):
    """Places a stone at grid position (i, j), updates all sets/lists,
    checks for a win/draw and switches the turn. Used for both human and
    bot moves."""
    global turn, winner, last_move

    assert (i, j) not in occupied_set, f"Cell {(i, j)} is already occupied!"

    px, py = grid_to_px(i, j)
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

    i = round((mouse_x - BOARD_LEFT) / gap)
    j = round((mouse_y - BOARD_TOP) / gap)

    if i < 0 or i >= GRID_SIZE or j < 0 or j >= GRID_SIZE:
        return None

    px, py = grid_to_px(i, j)

    if (mouse_x - px) ** 2 + (mouse_y - py) ** 2 > radius ** 2:
        return None  # close to this intersection, but not close enough

    if (i, j) in occupied_set:
        return None

    return i, j


def draw_button(rect, bg_color, text, text_color=black, border_color=black):
    """Draws a rounded button with centered text, slightly brightened while
    the mouse hovers over it. Used for the bot on/off, bot color and reset
    buttons to avoid repeating the same draw/border/label code three times."""
    if rect.collidepoint(pygame.mouse.get_pos()):
        bg_color = tuple(min(255, c + 25) for c in bg_color)  # hover effect
    pygame.draw.rect(screen, bg_color, rect, border_radius=12)
    pygame.draw.rect(screen, border_color, rect, 3, border_radius=12)
    label = font.render(text, True, text_color)
    screen.blit(label, label.get_rect(center=rect.center))


def draw_board():
    """Draws the current game state (grid, stones, hover preview, last-move
    highlight, buttons, title/status line) and flips the display. Pulled out
    into its own function so it can be called on demand - e.g. right after
    the human's move, to render it immediately before the (potentially
    slow) bot calculation starts, instead of only picking it up on the
    next loop iteration."""
    screen.fill(bg_color)

    # board surface: a lighter wood panel slightly larger than the grid
    board_panel = pygame.Rect(
        BOARD_LEFT - BOARD_MARGIN, BOARD_TOP - BOARD_MARGIN,
        BOARD_PIXEL_SIZE + 2 * BOARD_MARGIN, BOARD_PIXEL_SIZE + 2 * BOARD_MARGIN,
    )
    pygame.draw.rect(screen, board_color, board_panel, border_radius=10)

    for i in range(GRID_SIZE):
        px, _ = grid_to_px(i, 0)
        pygame.draw.line(screen, black, (px, BOARD_TOP), (px, BOARD_BOTTOM), 3)

    for j in range(GRID_SIZE):
        _, py = grid_to_px(0, j)
        pygame.draw.line(screen, black, (BOARD_LEFT, py), (BOARD_RIGHT, py), 3)  # odd width keeps lines exactly centered

    for px, py, color in circles_white:
        pygame.draw.circle(screen, color, (px, py), radius)
        pygame.draw.circle(screen, black, (px, py), radius, 2)  # outline so white stones stand out
    for px, py, color in circles_black:
        pygame.draw.circle(screen, color, (px, py), radius)

    # title and status line above the board (replaces the old winner popup
    # that covered the board)
    board_center_x = BOARD_LEFT + BOARD_PIXEL_SIZE // 2
    title = title_font.render("Gomoku", True, text_light)
    screen.blit(title, title.get_rect(center=(board_center_x, 40)))

    if winner == 'Draw':
        status_text = "It's a draw!"
    elif winner is not None:
        status_text = f"{winner} wins!"
    elif is_bot_turn():
        status_text = "Bot is thinking..."
    else:
        status_text = "Black's turn" if turn else "White's turn"
    status = status_font.render(status_text, True, text_light)
    screen.blit(status, status.get_rect(center=(board_center_x, 84)))

    # hover preview - only while it's the human's turn and the game is running
    if winner is None and not is_bot_turn():
        hovered = get_hovered_cell(pygame.mouse.get_pos())
        if hovered is not None:
            i, j = hovered
            px, py = grid_to_px(i, j)
            preview_color = black if turn else white

            # circles with alpha need their own surface - drawing directly
            # onto `screen` with a plain color tuple ignores transparency
            preview_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(preview_surface, (*preview_color, 120), (radius, radius), radius)
            screen.blit(preview_surface, (px - radius, py - radius))

    # highlight the most recently placed stone
    if last_move is not None:
        last_px, last_py = last_move
        pygame.draw.circle(screen, (255, 0, 0), (last_px, last_py), radius, 3)

    # buttons
    draw_button(reset_button_rect, (225, 205, 170), "New game")

    bot_button_color = (100, 200, 100) if BOT_ENABLED else (180, 180, 180)
    draw_button(bot_button_rect, bot_button_color, "Bot: ON" if BOT_ENABLED else "Bot: OFF")

    bot_color_text = "Bot: White" if BOT_PLAYS_WHITE else "Bot: Black"
    bot_color_bg = (180, 180, 255) if BOT_ENABLED else (210, 210, 210)
    bot_color_text_color = black if BOT_ENABLED else (130, 130, 130)
    bot_color_border = black if BOT_ENABLED else (150, 150, 150)
    draw_button(bot_color_button_rect, bot_color_bg, bot_color_text, bot_color_text_color, bot_color_border)

    # game over: dim the board (stones stay visible) and show a big result
    # box next to it, so it's obvious the game has ended without covering
    # the board
    if winner is not None:
        veil = pygame.Surface(board_panel.size, pygame.SRCALPHA)
        pygame.draw.rect(veil, (0, 0, 0, 110), veil.get_rect(), border_radius=10)
        screen.blit(veil, board_panel.topleft)

        pygame.draw.rect(screen, board_color, banner_rect, border_radius=16)
        pygame.draw.rect(screen, black, banner_rect, 4, border_radius=16)

        result_text = "It's a draw!" if winner == 'Draw' else f"{winner} wins!"
        result = banner_font.render(result_text, True, black)
        screen.blit(result, result.get_rect(center=(banner_rect.centerx, banner_rect.centery - 30)))
        draw_button(banner_button_rect, (225, 205, 170), "New game")

    pygame.display.flip()


reset_game()

running = True
while running:
    draw_board()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # left click only 
            if reset_button_rect.collidepoint(event.pos) or (
                winner is not None and banner_button_rect.collidepoint(event.pos)
            ):
                reset_game()
                continue

            if bot_button_rect.collidepoint(event.pos):
                BOT_ENABLED = not BOT_ENABLED
                continue

            if bot_color_button_rect.collidepoint(event.pos):
                if BOT_ENABLED:
                    BOT_PLAYS_WHITE = not BOT_PLAYS_WHITE
                continue

            if winner is not None or is_bot_turn():
                continue

            # human move
            clicked = get_hovered_cell(event.pos)
            if clicked is not None:
                i, j = clicked
                place_stone(i, j, is_black=turn)
                draw_board()  # render the human's stone immediately,
                              # before the (slow) bot calculation below

    # bot move: runs outside the event loop, since it's not tied to a click
    if winner is None and is_bot_turn():
        own_set, opponent_set = (white_set, black_set) if BOT_PLAYS_WHITE else (black_set, white_set)
        bot_i, bot_j = get_bot_move(own_set, opponent_set, occupied_set)
        place_stone(bot_i, bot_j, is_black=not BOT_PLAYS_WHITE)

    clock.tick(60)

pygame.quit()
sys.exit()