import random

class kevin:
    """
    Kevin wählt am Anfang zufällig EINEN Move aus `moves`
    und benutzt diesen für das gesamte Spiel.
    """
    def __init__(self, moves):
        self.moves = moves
        self.fixed_move = random.choice(self.moves)

    def make_throw(self):
        return self.fixed_move

class anna:
    """
    Erste N Züge (z.B. 500) immer moves[0], #she chooses the first move in the list
    danach immer moves[-1].
    """
    def __init__(self, moves, switch_round=500):
        self.moves = moves
        self.current_index = 0
        self.switch_round = switch_round

    def make_throw(self):
        if self.current_index < self.switch_round:
            move = self.moves[0]
        else:
            move = self.moves[-1]
        self.current_index += 1
        return move

class hildegard:
    """
    1. Wurf: immer 'scissors' (falls vorhanden, sonst letzter Move)
    Danach: 70% 'paper', 30% 'rock' (falls vorhanden),
    sonst fallback auf die ersten beiden Moves.
    """
    def __init__(self, moves):
        self.moves = moves
        self.is_first_throw = True

        # Versuche, rock/paper/scissors in moves zu finden
        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1 if len(moves) > 1 else 0]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

    def make_throw(self):
        if self.is_first_throw:
            self.is_first_throw = False
            return self.scissors
        else:
            # 70% Papier, 30% Stein (oder die Fallback-Varianten)
            return random.choices(
                [self.paper, self.rock],
                weights=[70, 30],
                k=1
            )[0]


class alberta:
    """
    Gerade Runden: immer 'paper'
    Ungerade Runden: 40% 'rock', 60% 'scissors'
    (mit Fallbacks wenn Namen nicht exakt so in moves stehen).
    """
    def __init__(self, moves):
        self.moves = moves
        self.round = 0

        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1 if len(moves) > 1 else 0]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

    def make_throw(self):
        self.round += 1
        if self.round % 2 == 0:
            return self.paper
        else:
            return random.choices(
                [self.rock, self.scissors],
                weights=[40, 60],
                k=1
            )[0]


class detlef:
    """
    Zyklus über alle Moves in `moves`:
    moves[0] -> moves[1] -> ... -> moves[-1] -> moves[0] -> ...
    (Standard: rock -> paper -> scissors -> ...)
    """
    def __init__(self, moves):
        self.moves = moves
        self.current_index = 0

    def make_throw(self):
        move = self.moves[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.moves)
        return move


class bernd:
    """
    Zyklus: rock, rock, paper, paper, scissors, scissors
    (oder Fallback, wenn Namen fehlen).
    """
    def __init__(self, moves):
        self.moves = moves

        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1 if len(moves) > 1 else 0]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

        self.sequence = [
            self.rock, self.rock,
            self.paper, self.paper,
            self.scissors, self.scissors,
        ]
        self.current_index = 0

    def make_throw(self):
        move = self.sequence[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.sequence)
        return move


class norbert:
    """
    Reiner Zufalls-Bot: wählt jeden Zug gleichverteilt aus `moves`.
    """
    def __init__(self, moves):
        self.moves = moves

    def make_throw(self):
        return random.choice(self.moves)



if __name__ == "__main__":
    moves = ["rock", "paper", "scissors"]

    h = hildegard(moves)
    k = kevin(moves)
    a = alberta(moves)
    d = detlef(moves)
    b = bernd(moves)
    n = norbert(moves)
    an = anna(moves, switch_round=5)

    print("Hildegard:")
    for i in range(13):
        print(f"Throw {i + 1}: {h.make_throw()}")

    print("\nKevin:")
    for i in range(13):
        print(f"Throw {i + 1}: {k.make_throw()}")

    print("\nAlberta:")
    for i in range(13):
        print(f"Throw {i + 1}: {a.make_throw()}")

    print("\nDetlef:")
    for i in range(13):
        print(f"Throw {i + 1}: {d.make_throw()}")

    print("\nBernd:")
    for i in range(13):
        print(f"Throw {i + 1}: {b.make_throw()}")

    print("\nNorbert:")
    for i in range(13):
        print(f"Throw {i + 1}: {n.make_throw()}")

    print("\nAnna:")
    for i in range(13):
        print(f"Throw {i + 1}: {an.make_throw()}")