from board import GRID_SIZE, WIN_LENGTH


def get_bot_move(own_set, opponent_set, free_set):
    """Gibt die nächste Zugkoordinate (i, j) für den Bot zurück.

    own_set:       Set der eigenen Steine
    opponent_set:  Set der gegnerischen Steine
    free_set:      Set aller noch freien Felder

    TODO (Prioritätenliste):
        1. Sofortigen Gewinnzug finden und spielen
        2. Gegnerischen Gewinnzug blocken
        3. Eigene starke Bedrohung aufbauen (z.B. offene Dreierreihe)
        4. Gegnerische offene Dreierreihe blocken
        5. Fallback-Zug (z.B. nahe der Brettmitte / bestehender Steine)
    """
    raise NotImplementedError


def count_line(i, j, dx, dy, player_set):
    """TODO: Länge einer Reihe ab (i, j) in Richtung (dx, dy) zählen,
    inkl. Info ob die Enden offen oder blockiert sind.
    Baustein für die Bedrohungserkennung in get_bot_move.
    """
    raise NotImplementedError