import pygame
import sys

# pygame initialisieren
pygame.init()

# Fenstergröße
width, height = 1920, 1000
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Gomoku")

# Farben
white = (255, 255, 255)
black = (0, 0, 0)
bg_color = (200, 200, 255)

radius = 20
gap = 60
turn = True
circles_black = []
circles_white = []

occupied_set = set()
free_set = set((i, j) for i in range(15) for j in range(15))

black_set = set()
white_set = set()

winner = None

font = pygame.font.SysFont(None, 60)

clock = pygame.time.Clock()


def check_win(i, j, color, black_set, white_set, win_length=5):
    player_set = black_set if color == 'black' else white_set

    # vier Richtungen: horizontal, vertikal, diagonal ↘, diagonal ↗
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

    for dx, dy in directions:
        count = 1  # aktueller Stein zählt
        # Richtung vorwärts
        step = 1
        while (i + step * dx, j + step * dy) in player_set:
            count += 1
            step += 1
        # Richtung rückwärts
        step = 1
        while (i - step * dx, j - step * dy) in player_set:
            count += 1
            step += 1
        if count >= win_length:
            return True

    return False


# Hauptschleife
running = True
while running:
    screen.fill(bg_color)

    # Grid
    # Vertikale Linien
    for px in range(0, 15 * gap, gap):
        pygame.draw.line(screen, black, (px + 480, 130), (px + 480, 970), 3)

    # Horizontale Linien
    for py in range(0, 15 * gap, gap):
        pygame.draw.line(screen, black, (480, py + 130), (1320, py + 130), 3)

    # Steine
    for px, py, color in circles_white:
        pygame.draw.circle(screen, color, (px, py), radius)
    for px, py, color in circles_black:
        pygame.draw.circle(screen, color, (px, py), radius)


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
            mouse_x, mouse_y = event.pos

            for i in range(15):
                for j in range(15):
                    px = 480 + i * gap
                    py = 130 + j * gap
                    if (mouse_x - px) ** 2 + (mouse_y - py) ** 2 <= radius ** 2:
                        if (i, j) not in occupied_set:
                            color = black if turn else white
                            if turn:
                                circles_black.append((px, py, color))
                                black_set.add((i, j))
                                if check_win(i, j, 'black', black_set, white_set):
                                    winner = 'Schwarz'

                            else:
                                circles_white.append((px, py, color))
                                white_set.add((i, j))
                                if check_win(i, j, 'white', black_set, white_set):
                                    winner = 'Weiß'
                            occupied_set.add((i, j))
                            free_set.remove((i, j))
                            turn = not turn

    clock.tick(60)

pygame.quit()
sys.exit()