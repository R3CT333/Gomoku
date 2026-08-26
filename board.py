
GRID_SIZE = 15
WIN_LENGTH = 5


def check_win(i, j, player_set, win_length=WIN_LENGTH):

    # vier directions: horizontal, vertical, diagonal ↘, diagonal ↗
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

    for dx, dy in directions:
        count = 1  # current piece
        # forwards
        step = 1
        while (i + step * dx, j + step * dy) in player_set:
            count += 1
            step += 1
        # backwards
        step = 1
        while (i - step * dx, j - step * dy) in player_set:
            count += 1
            step += 1
        if count >= win_length:
            return True

    return False