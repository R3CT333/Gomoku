import pygame
import sys

from board import check_win, GRID_SIZE
from bot import get_bot_move

pygame.init()

width, height = 1920, 1000
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Gomoku")

white = (255, 255, 255)
black = (0, 0, 0)
bg_color = (200, 200, 255)

radius = 20
gap = 60
turn = True  # True = Schwarz am Zug, False = Weiß am Zug
circles_black = []
circles_white = []

occupied_set = set()
free_set = set((i, j) for i in range(GRID_SIZE) for j in range(GRID_SIZE))

black_set = set()
white_set = set()

winner = None  # None = Spiel läuft, sonst 'Schwarz' / 'Weiß'

BOT_PLAYS_WHITE = True  # Bot übernimmt Weiß, Mensch spielt Schwarz

font = pygame.font.SysFont(None, 60)

clock = pygame.time.Clock()


def place_stone(i, j, is_black):
    """Setzt einen Stein bei Grid-Position (i, j), aktualisiert alle
    Sets/Listen, prüft auf Sieg und wechselt den Zug. Wird sowohl für
    menschliche als auch für Bot-Züge verwendet."""
    global turn, winner

    assert (i, j) not in occupied_set, f"Feld {(i, j)} ist bereits belegt!"

    px = 480 + i * gap
    py = 130 + j * gap
    color = black if is_black else white

    if is_black:
        circles_black.append((px, py, color))
        black_set.add((i, j))
        if check_win(i, j, black_set):
            winner = 'Schwarz'
    else:
        circles_white.append((px, py, color))
        white_set.add((i, j))
        if check_win(i, j, white_set):
            winner = 'Weiß'

    occupied_set.add((i, j))
    free_set.remove((i, j))
    turn = not turn


running = True
while running:
    screen.fill(bg_color)

    for px in range(0, GRID_SIZE * gap, gap):
        pygame.draw.line(screen, black, (px + 480, 130), (px + 480, 970), 3)

    for py in range(0, GRID_SIZE * gap, gap):
        pygame.draw.line(screen, black, (480, py + 130), (1320, py + 130), 3)

    for px, py, color in circles_white:
        pygame.draw.circle(screen, color, (px, py), radius)
    for px, py, color in circles_black:
        pygame.draw.circle(screen, color, (px, py), radius)

    # Gewinner-Overlay
    if winner is not None:
        box_width, box_height = 500, 150
        box_x = width // 2 - box_width // 2
        box_y = height // 2 - box_height // 2
        pygame.draw.rect(screen, white, (box_x, box_y, box_width, box_height))
        pygame.draw.rect(screen, black, (box_x, box_y, box_width, box_height), 3)
        text = font.render(f"{winner} hat gewonnen!", True, black)
        text_rect = text.get_rect(center=(width // 2, height // 2))
        screen.blit(text, text_rect)

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and winner is None:
            # Nur reagieren, wenn gerade der Mensch am Zug ist
            if BOT_PLAYS_WHITE and not turn:
                continue

            mouse_x, mouse_y = event.pos

            for i in range(GRID_SIZE):
                for j in range(GRID_SIZE):
                    px = 480 + i * gap
                    py = 130 + j * gap
                    if (mouse_x - px) ** 2 + (mouse_y - py) ** 2 <= radius ** 2:
                        if (i, j) not in occupied_set:
                            place_stone(i, j, is_black=turn)

    # Bot-Zug: läuft außerhalb der Event-Schleife, da nicht an einen Klick gebunden
    if winner is None and BOT_PLAYS_WHITE and not turn:
        bot_i, bot_j = get_bot_move(white_set, black_set, occupied_set)
        place_stone(bot_i, bot_j, is_black=False)

    clock.tick(60)

pygame.quit()
sys.exit()