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


x, y = width // 2, height // 2
radius = 20
speed = 2
gap = 60
turn = True
circles_black = []
circles_white = []

occupied_set = set()
free_set = set((i, j) for i in range(15) for j in range(15))

black_set = set()
white_set = set()

clock = pygame.time.Clock()



def check_win(i, j, color, black_set, white_set, win_length=5):
    if color == 'black':
        player_set = black_set
    else:
        player_set = white_set

    # vier Richtungen: horizontal, vertikal, diagonal ↘, diagonal ↗
    directions = [(1,0), (0,1), (1,1), (1,-1)]

    for dx, dy in directions:
        count = 1  # aktueller Stein zählt
        # Richtung vorwärts
        step = 1
        while (i + step*dx, j + step*dy) in player_set:
            count += 1
            step += 1
        # Richtung rückwärts
        step = 1
        while (i - step*dx, j - step*dy) in player_set:
            count += 1
            step += 1
        if count >= win_length:
            return True

    return False

# Hauptschleife
running = True
while running:
    screen.fill(bg_color)
    #grid
    #Vertikale Linien
    for x in range(0, 15*gap, gap):
        pygame.draw.line(screen, black, (x + 480, 130), (x + 480, 970), 3)

    #Horizontale Linien
    for x in range(0, 15*gap, gap):
        pygame.draw.line(screen, black, (480, x + 130), (1320, x + 130), 3)

    #Steine
    for x, y, color in circles_white:
        pygame.draw.circle(screen, color, (x, y), radius)
    for x, y, color in circles_black:
        pygame.draw.circle(screen, color, (x, y), radius)



    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:  
            mouse_x, mouse_y = event.pos  

            for i in range(15):
                for j in range(15):
                    x = 480 + i * gap
                    y = 130 + j * gap
                    if (mouse_x - x)**2 + (mouse_y - y)**2 <= 20**2:
                        #print(f"Event ausgelöst an Punkt ({i},{j})")
                        #print(free_set)
                        if (i, j) not in occupied_set:  
                            color = black if turn else white
                            if turn:
                                circles_black.append((x, y, color))
                                black_set.add((i, j))
                                if check_win(i, j, 'black', black_set, white_set):
                                    print("Schwarz gewinnt!")
                            else:
                                circles_white.append((x, y, color))
                                white_set.add((i, j))
                                if check_win(i, j, 'white', black_set, white_set):
                                    print("Weiß gewinnt!")
                            occupied_set.add((i, j))
                            free_set.remove((i, j))
                            turn = not turn

                                    

    clock.tick(60)
pygame.quit()
sys.exit()