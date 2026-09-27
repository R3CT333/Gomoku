"""
Pure game logic, no pygame dependency.
Works exclusively with grid coordinates (i, j), 0..GRID_SIZE-1.
"""

GRID_SIZE = 15
WIN_LENGTH = 5


def check_win(i, j, player_set, win_length=WIN_LENGTH):
    """Checks whether the stone last placed at (i, j) forms a winning line.

    player_set: set of the grid coordinates of the player who just moved
                (e.g. black_set or white_set).
    """
    # four directions: horizontal, vertical, diagonal down-right, diagonal up-right
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

    for dx, dy in directions:
        count = 1  # the current stone counts already
        # forward direction
        step = 1
        while (i + step * dx, j + step * dy) in player_set:
            count += 1
            step += 1
        # backward direction
        step = 1
        while (i - step * dx, j - step * dy) in player_set:
            count += 1
            step += 1
        if count >= win_length:
            return True

    return False