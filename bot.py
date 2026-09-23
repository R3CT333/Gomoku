"""
Regelbasierter Gomoku-Bot.
Arbeitet ausschließlich mit Grid-Koordinaten (i, j), keine Pygame-Abhängigkeit.
"""

from board import GRID_SIZE, WIN_LENGTH

DIRECTIONS = [(1, 0), (0, 1), (1, 1), (1, -1)]


def get_bot_move(own_set, opponent_set, occupied_set):
    """Gibt die nächste Zugkoordinate (i, j) für den Bot zurück.

    own_set:       Set der eigenen Steine
    opponent_set:  Set der gegnerischen Steine
    occupied_set:  Set aller belegten Felder (own_set | opponent_set)

    Prioritätenliste (v1, simpel):
        1. Sofortigen Gewinnzug finden und spielen
        2. Gegnerischen Gewinnzug blocken
        3. Zug mit bester eigener Bewertung (evaluate_position) spielen
    """
    candidates = get_candidate_moves(occupied_set)

    # 1. sofortigen Gewinnzug suchen
    for (i, j) in candidates:
        if evaluate_position(i, j, own_set, occupied_set) >= WIN_LENGTH:
            return (i, j)

    # 2. gegnerischen Gewinnzug blocken
    for (i, j) in candidates:
        if evaluate_position(i, j, opponent_set, occupied_set) >= WIN_LENGTH:
            return (i, j)

    # 3. Fallback - Zug mit höchster eigener Bewertung
    best_move = None
    best_score = -1

    for (i, j) in candidates:
        score = evaluate_position(i, j, own_set, occupied_set)
        if score > best_score:
            best_score = score
            best_move = (i, j)

    return best_move


def get_candidate_moves(occupied_set, radius=2):
    """Liefert eine Liste sinnvoller Kandidatenfelder (i, j).

    - Wenn occupied_set leer ist (erster Zug): Brettmitte zurückgeben.
    - Sonst: alle freien Felder im Umkreis `radius` um bereits gesetzte Steine.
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
                    continue  # außerhalb des Bretts
                if (cand_i, cand_j) in occupied_set:
                    continue  # schon belegt

                candidates.add((cand_i, cand_j))

    return list(candidates)


def evaluate_position(i, j, player_set, occupied_set):
    """Bewertet, wie stark ein (noch nicht gesetzter) Stein von `player_set`
    an Position (i, j) wäre. Prüft alle 4 Richtungen und gibt die längste
    gefundene Reihe zurück (inkl. des simulierten Steins selbst).
    """
    best_length = 1  # der simulierte Stein selbst zählt schon als 1

    for dx, dy in DIRECTIONS:
        length, _ends_open = count_direction(i, j, dx, dy, player_set, occupied_set)
        best_length = max(best_length, length)

    return best_length


def count_direction(i, j, dx, dy, player_set, occupied_set):
    """Zählt für eine simulierte Position (i, j), wie lang die Reihe in
    Richtung (dx, dy) (inkl. Gegenrichtung) wäre, falls dort ein Stein von
    `player_set` läge.

    Rückgabe: (length, (front_open, back_open))
        length:      Gesamtlänge der Reihe inkl. des simulierten Steins
        front_open:  Ist das Feld direkt hinter dem vorderen Ende frei?
        back_open:   Ist das Feld direkt hinter dem hinteren Ende frei?

    Hinweis: (i, j) selbst wird NICHT in player_set benötigt - die Funktion
    geht davon aus, dass dort simuliert ein Stein gesetzt würde.
    """
    forward_count, front_open = _count_and_check_end(i, j, dx, dy, player_set, occupied_set)
    backward_count, back_open = _count_and_check_end(i, j, -dx, -dy, player_set, occupied_set)

    length = forward_count + backward_count + 1
    return length, (front_open, back_open)


def _is_open(pos, player_set, occupied_set):
    """Prüft, ob ein Feld hinter dem Ende einer Reihe 'offen' ist.

    Offen heißt: Feld liegt auf dem Brett UND ist nicht belegt.
    Liegt es außerhalb des Bretts, oder ist es vom Gegner besetzt
    (in occupied_set aber nicht in player_set), gilt es als blockiert.
    """
    pi, pj = pos

    if pi < 0 or pi >= GRID_SIZE or pj < 0 or pj >= GRID_SIZE:
        return False  # außerhalb des Bretts -> blockiert

    return pos not in occupied_set  # frei -> offen, belegt (Gegner) -> blockiert


def _count_and_check_end(i, j, dx, dy, player_set, occupied_set):
    """Läuft von (i, j) aus in Richtung (dx, dy), solange dort eigene Steine
    liegen, und zählt sie. Gibt danach zusätzlich zurück, ob das Feld direkt
    hinter dem gefundenen Ende offen ist.
    """
    count = 0
    step = 1

    while (i + step * dx, j + step * dy) in player_set:
        count += 1
        step += 1

    end_pos = (i + step * dx, j + step * dy)  # erstes Feld, das nicht mehr passt
    open_end = _is_open(end_pos, player_set, occupied_set)

    return count, open_end