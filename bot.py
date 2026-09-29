"""
Rule-based Gomoku bot.
Works exclusively with grid coordinates (i, j), no pygame dependency.
"""

import random

from board import GRID_SIZE, WIN_LENGTH

DIRECTIONS = [(1, 0), (0, 1), (1, 1), (1, -1)]
WIN_SCORE = 100_000  # fixed value for "this is a winning move" - a game rule, not a tuning parameter

DEBUG = True  # if True: prints to the console which candidates were scored how

# How close a candidate's score must be to the best one to still be
# considered "equally good" and eligible for random selection in the
# fallback step. Kept relative (percentage), not a fixed number, since raw
# scores range from ~1 to 10,000+ depending on line length. Thanks to the
# exponential length weighting below, two different lengths are always at
# least ~10x apart - a small percentage like this can therefore never pull
# in a genuinely weaker move, only vary the choice among truly equal ones.
RANDOM_TOLERANCE_RATIO = 0.03
RANDOM_TOLERANCE_MIN = 2  # small absolute floor, so low-magnitude scores (early game) still get some variety

# Tunable weights: determine how strongly individual patterns are scored.
# Deliberately kept in a dict so that later on multiple parameter sets can be
# pitted against each other and tuned e.g. via evolution/mutation, without
# having to change the rest of the code.
DEFAULT_WEIGHTS = {
    "length_base": 10,       # base of the exponential length weighting (see below)
    "open_both_mult": 1.5,   # factor applied when both ends of a line are open
    "open_one_mult": 1.1,    # factor applied when exactly one end is open
    "block_weight": 1.2,     # how strongly opponent threats are weighted
}


def get_bot_move(own_set, opponent_set, occupied_set, weights=DEFAULT_WEIGHTS):
    """Returns the next move coordinate (i, j) for the bot.

    own_set:       set of the bot's own stones
    opponent_set:  set of the opponent's stones
    occupied_set:  set of all occupied cells (own_set | opponent_set)
    weights:       tunable weights (see DEFAULT_WEIGHTS), swappable later
                   e.g. for evolutionary optimization

    Approach:
        1. Hard rule: always take an immediate winning move (if one exists)
        2. Hard rule: always block an immediate opponent winning move
        3. Otherwise: compute a combined score for each candidate from its
           own build-up value plus its weighted opponent threat value. Among
           all candidates within RANDOM_TOLERANCE_RATIO of the best score,
           pick one at random - this keeps play strength unchanged (only
           genuinely equal moves are considered) while avoiding fully
           deterministic play, so the bot doesn't react identically every
           time to the same opening.
    """
    candidates = get_candidate_moves(occupied_set)

    # 1. look for an immediate winning move (hard rule, not tunable)
    for (i, j) in candidates:
        if evaluate_position(i, j, own_set, occupied_set, weights) >= WIN_SCORE:
            if DEBUG:
                print(f"[bot] Winning move found: {(i, j)}")
            return (i, j)

    # 2. block an immediate opponent winning move (hard rule, not tunable)
    for (i, j) in candidates:
        if evaluate_position(i, j, opponent_set, occupied_set, weights) >= WIN_SCORE:
            if DEBUG:
                print(f"[bot] Blocking opponent winning move: {(i, j)}")
            return (i, j)

    # 3. fallback - combined score from own build-up and opponent threat
    scored_candidates = []  # (combined_score, move, own_score, opponent_score)

    for (i, j) in candidates:
        own_score = evaluate_position(i, j, own_set, occupied_set, weights)
        opponent_score = evaluate_position(i, j, opponent_set, occupied_set, weights)
        combined_score = own_score + weights["block_weight"] * opponent_score
        scored_candidates.append((combined_score, (i, j), own_score, opponent_score))

    best_score = max(entry[0] for entry in scored_candidates)
    tolerance = max(best_score * RANDOM_TOLERANCE_RATIO, RANDOM_TOLERANCE_MIN)

    # all candidates close enough to the best score count as "equally good"
    near_best = [entry for entry in scored_candidates if entry[0] >= best_score - tolerance]
    best_move = random.choice(near_best)[1]

    if DEBUG:
        scored_candidates.sort(key=lambda entry: entry[0], reverse=True)
        print(f"[bot] Fallback - top candidates ({len(near_best)} within tolerance, chosen: {best_move}):")
        for combined_score, move, own_score, opponent_score in scored_candidates[:5]:
            print(f"       {move}: combined={combined_score:.1f}  own={own_score}  opponent={opponent_score}")

    return best_move


def is_draw(occupied_set, set_a, set_b):
    """Returns True if the game is a guaranteed draw: no player can ever
    reach a 5-in-a-row anymore.

    Reuses the same "dead line" check the bot already applies to single
    candidate moves (see count_direction / total_potential), just applied
    across every current candidate cell and both players. If not a single
    candidate cell, for either player, in any direction, still has enough
    room for a 5-in-a-row (total_potential >= WIN_LENGTH), the game can no
    longer be won by anyone.
    """
    candidates = get_candidate_moves(occupied_set)

    for player_set in (set_a, set_b):
        for (i, j) in candidates:
            for dx, dy in DIRECTIONS:
                _length, total_potential, _open_ends = count_direction(i, j, dx, dy, player_set, occupied_set)
                if total_potential >= WIN_LENGTH:
                    return False  # a win is still theoretically possible here

    return True


def get_candidate_moves(occupied_set, radius=2):
    """Returns a list of reasonable candidate moves (i, j).

    - If occupied_set is empty (first move): return the board center.
    - Otherwise: all free cells within `radius` of already placed stones.
    """
    if not occupied_set:
        center = GRID_SIZE // 2
        return [(center, center)]

    candidates = set()

    for (stone_i, stone_j) in occupied_set:
        for delta_i in range(-radius, radius + 1):
            for delta_j in range(-radius, radius + 1):
                cand_i, cand_j = stone_i + delta_i, stone_j + delta_j

                if cand_i < 0 or cand_i >= GRID_SIZE or cand_j < 0 or cand_j >= GRID_SIZE:
                    continue  # outside the board
                if (cand_i, cand_j) in occupied_set:
                    continue  # already occupied

                candidates.add((cand_i, cand_j))

    return list(candidates)


def evaluate_position(i, j, player_set, occupied_set, weights=DEFAULT_WEIGHTS):
    """Scores how strong a (not yet placed) stone of `player_set` would be
    at position (i, j). Checks all 4 directions and returns the highest
    score found.

    Scoring logic per direction (see _score_for_line):
        - length >= WIN_LENGTH  -> WIN_SCORE (winning move)
        - lines without enough total room for 5 (total_potential < WIN_LENGTH)
          count as "dead", no matter what the next cell looks like
        - among "alive" lines, length always takes priority: a longer line
          ALWAYS beats a shorter one, no matter how open the shorter one is
        - among lines of equal length, more open lines are favored slightly
    """
    best_score = 1  # the simulated stone itself, in case no direction adds more

    for dx, dy in DIRECTIONS:
        length, total_potential, open_ends = count_direction(i, j, dx, dy, player_set, occupied_set)
        score = _score_for_line(length, total_potential, open_ends, weights)
        best_score = max(best_score, score)

    return best_score


def _score_for_line(length, total_potential, open_ends, weights):
    """Turns the analysis of a simulated line into a score.

    length:          current length of the line (including the simulated stone)
    total_potential: maximum reachable length if the entire free run on both
                      sides is counted in (see count_direction)
    open_ends:       number of open ends (0, 1 or 2) - fine-grained weighting
    weights:         tunable weights (see DEFAULT_WEIGHTS)

    score = length_base ** length * openness factor.

    The EXPONENTIAL length weighting matters: it ensures that every
    additional length beats ANY possible openness difference among shorter
    lines (length always takes priority). At the same time it makes sure the
    gap between, say, an open four (open_ends=2, essentially unblockable
    since it wins on two cells at once) and a regular four (open_ends=1,
    still blockable on one side) is large enough - a purely additive bonus
    formula (an earlier approach) only separated these two critically
    different cases by a small fixed amount.
    """
    if length >= WIN_LENGTH:
        return WIN_SCORE

    if total_potential < WIN_LENGTH:
        return length  # "dead" line - can never reach 5, barely any value

    base_score = weights["length_base"] ** length

    if open_ends == 2:
        return base_score * weights["open_both_mult"]
    elif open_ends == 1:
        return base_score * weights["open_one_mult"]
    else:
        return base_score  # (practically never hit here)


def count_direction(i, j, dx, dy, player_set, occupied_set):
    """Analyzes, for a simulated position (i, j), how strong the line in
    direction (dx, dy) (including the opposite direction) would be if a
    stone of `player_set` were placed there.

    Returns: (length, total_potential, open_ends)
        length:          total length of the line, including the simulated stone
        total_potential: maximum reachable length if the entire free run on
                         both sides is counted in. If this value is
                         < WIN_LENGTH, this line can NEVER become a winning
                         line (e.g. open, but not enough room behind it) and
                         counts as "dead".
        open_ends:       number of ends (0, 1 or 2) whose directly adjacent
                         cell is free - used for the fine-grained weighting
                         between single-/double-sided open threats.

    Note: (i, j) itself does NOT need to be in player_set - the function
    assumes a stone would be simulated there.
    """
    forward_count, forward_free_run = _count_and_check_end(i, j, dx, dy, player_set, occupied_set)
    backward_count, backward_free_run = _count_and_check_end(i, j, -dx, -dy, player_set, occupied_set)

    length = forward_count + backward_count + 1
    total_potential = length + forward_free_run + backward_free_run
    open_ends = int(forward_free_run > 0) + int(backward_free_run > 0)

    return length, total_potential, open_ends


def _count_free_run(pos, dx, dy, occupied_set):
    """Counts how many cells starting at `pos` (inclusive), in direction
    (dx, dy), are free in a row, until either the board ends or an occupied
    cell is hit. Used to check whether there is still enough room behind a
    line's end for a 5-in-a-row.
    """
    count = 0
    pi, pj = pos

    while 0 <= pi < GRID_SIZE and 0 <= pj < GRID_SIZE and (pi, pj) not in occupied_set:
        count += 1
        pi += dx
        pj += dy

    return count


def _count_and_check_end(i, j, dx, dy, player_set, occupied_set):
    """Walks from (i, j) in direction (dx, dy) as long as there are own
    stones there, counting them. Also returns how many free cells follow
    right after (0 if the end is blocked).
    """
    count = 0
    step = 1

    while (i + step * dx, j + step * dy) in player_set:
        count += 1
        step += 1

    end_pos = (i + step * dx, j + step * dy)  # first cell that no longer matches
    free_run = _count_free_run(end_pos, dx, dy, occupied_set)

    return count, free_run