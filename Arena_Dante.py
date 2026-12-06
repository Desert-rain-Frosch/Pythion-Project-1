import random
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from collections import defaultdict, deque


print("Graphs will be saved in:", os.getcwd())


def wait_for_enter():
    input("\nPress Enter to continue...")


# ============================================================
# YOUR LEARNING AGENT
# ============================================================

class Expert:
    """
    Learns which choices give the best result in a particular context.
    Uses only the last 'window' rounds.
    """

    def __init__(self, name, ctx_fn, choices, window):
        self.name = name
        self.ctx_fn = ctx_fn
        self.choices = choices
        self.max_len = window
        self.history = deque()
        self.stats = defaultdict(lambda: {c: [0, 0] for c in choices})

    def propose(self, key, min_obs=5):
        row = self.stats[key]

        values = {
            c: row[c][0] / row[c][1]
            for c in self.choices
            if row[c][1] >= min_obs
        }

        unknown = [c for c in self.choices if row[c][1] < min_obs]

        if not values:
            return None

        best = max(values.values())

        if best <= 0 and unknown:
            return random.choice(unknown)

        return random.choice([c for c in values if values[c] == best])

    def learn(self, key, choice, result):
        self.history.append((key, choice, result))
        self.stats[key][choice][0] += result
        self.stats[key][choice][1] += 1

        if len(self.history) > self.max_len:
            old_key, old_choice, old_result = self.history.popleft()
            self.stats[old_key][old_choice][0] -= old_result
            self.stats[old_key][old_choice][1] -= 1


class organism:

    def __init__(
        self,
        possibleChoices,
        expert_window=100,
        select_window=30,
        warmup=None
    ):
        self.possibleChoices = possibleChoices
        self.warmup = (
            warmup if warmup is not None
            else 2 * len(possibleChoices)
        )

        self.untried = []
        self.t = 0
        self.my_hist = []
        self.res_hist = []
        self.pending = None
        self.current = None
        self.margin = 0.15

        h = self

        ctx = {
            "global": lambda: (),
            "last_result": lambda: h.res_hist[-1] if h.res_hist else None,
            "last_choice": lambda: h.my_hist[-1] if h.my_hist else None,
            "last_choice+result": lambda: (
                h.my_hist[-1], h.res_hist[-1]
            ) if h.my_hist else None,
            "last_2_choices": lambda: tuple(h.my_hist[-2:])
            if len(h.my_hist) >= 2 else None,
            "last_2_results": lambda: tuple(h.res_hist[-2:])
            if len(h.res_hist) >= 2 else None,
            "round_mod_2": lambda: h.t % 2,
            "round_mod_3": lambda: h.t % 3,
            "round_mod_4": lambda: h.t % 4,
            "round_mod_6": lambda: h.t % 6,
        }

        self.experts = {
            n: Expert(n, f, possibleChoices, expert_window)
            for n, f in ctx.items()
        }

        self.expert_rewards = {
            n: deque(maxlen=select_window)
            for n in ctx
        }

    def _score(self, name):
        r = self.expert_rewards[name]
        return sum(r) / len(r) if r else None

    def makeChoice(self):
        keys = {n: e.ctx_fn() for n, e in self.experts.items()}

        proposals = {}

        for n, e in self.experts.items():
            if keys[n] is not None:
                p = e.propose(keys[n])
                if p is not None:
                    proposals[n] = p

        if self.t < self.warmup:
            if not self.untried:
                self.untried = list(self.possibleChoices)

            choice = self.untried.pop(random.randrange(len(self.untried)))

        else:
            scored = {
                n: self._score(n)
                for n in proposals
                if self._score(n) is not None
            }

            if scored:
                best = max(scored.values())

                if (
                    self.current in scored
                    and scored[self.current] >= best - self.margin
                ):
                    followed = self.current
                else:
                    followed = random.choice([
                        n for n in scored if scored[n] == best
                    ])

                self.current = followed
                choice = proposals[followed]

            elif proposals:
                choice = (
                    proposals["global"]
                    if "global" in proposals
                    else random.choice(list(proposals.values()))
                )

            else:
                choice = random.choice(self.possibleChoices)

        self.pending = (keys, proposals, choice)
        return choice

    def processFeedback(self, result):
        keys, proposals, choice = self.pending

        for n, e in self.experts.items():
            if keys[n] is not None:
                e.learn(keys[n], choice, result)

        for n, p in proposals.items():
            if p == choice:
                self.expert_rewards[n].append(result)

        self.my_hist.append(choice)
        self.res_hist.append(result)
        self.t += 1


# ============================================================
# NORMAL ROCK-PAPER-SCISSORS RULES
# ============================================================

choices = ["rock", "paper", "scissors"]

win_rules = {
    "rock": ["scissors"],
    "paper": ["rock"],
    "scissors": ["paper"]
}


def det_win(player, opponent):
    if player == opponent:
        return 0
    elif opponent in win_rules[player]:
        return 1
    elif player in win_rules[opponent]:
        return -1
    else:
        return 0


# ============================================================
# CIRCLE 1: LIMBO - CHARON
# ============================================================

class charon:

    def __init__(self, moves):
        self.moves = moves
        self.fixed_move = random.choice(self.moves)

    def make_throw(self):
        return self.fixed_move


# ============================================================
# CIRCLE 2: LUST - MINOS
# ============================================================

class minos:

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


# ============================================================
# CIRCLE 3: GLUTTONY - CERBERUS
# ============================================================

class cerberus:

    def __init__(self, moves):
        self.moves = moves
        self.round = 0

        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

    def make_throw(self):
        self.round += 1

        if self.round % 2 == 0:
            return self.paper

        return random.choices(
            [self.rock, self.scissors],
            weights=[40, 60],
            k=1
        )[0]


# ============================================================
# CIRCLE 4: GREED - PLUTUS
# ============================================================

class plutus:

    def __init__(self, moves):
        self.moves = moves
        self.is_first_throw = True

        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

    def make_throw(self):
        if self.is_first_throw:
            self.is_first_throw = False
            return self.scissors

        return random.choices(
            [self.paper, self.rock],
            weights=[70, 30],
            k=1
        )[0]


# ============================================================
# CIRCLE 5: WRATH - PHLEGYAS
# ============================================================

class phlegyas:

    def __init__(self, moves):
        self.moves = moves

    def make_throw(self):
        return random.choice(self.moves)


# ============================================================
# CIRCLE 6: HERESY - THE FURIES
# ============================================================

class furies:

    def __init__(self, moves):
        self.moves = moves
        self.current_index = 0

    def make_throw(self):
        move = self.moves[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.moves)
        return move


# ============================================================
# CIRCLE 7: VIOLENCE - THE MINOTAUR
# ============================================================

class minotaur:

    def __init__(self, moves):
        self.moves = moves

        self.rock = "rock" if "rock" in moves else moves[0]
        self.paper = "paper" if "paper" in moves else moves[1]
        self.scissors = "scissors" if "scissors" in moves else moves[-1]

        self.sequence = [
            self.rock, self.rock,
            self.paper, self.paper,
            self.scissors, self.scissors
        ]

        self.current_index = 0

    def make_throw(self):
        move = self.sequence[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.sequence)
        return move


# ============================================================
# CIRCLE 8: FRAUD - THE MALEBRANCHE
# ============================================================

class malebranche:

    def __init__(self, moves, switch_interval=100, bias=0.40):
        self.moves = moves
        self.switch_interval = switch_interval
        self.bias = bias
        self.round = 0
        self.favoriteIndex = random.randrange(len(moves))

    def make_throw(self):
        self.round += 1

        if self.round % self.switch_interval == 0:
            self.favoriteIndex = random.randrange(len(self.moves))

        if random.random() < self.bias:
            return self.moves[self.favoriteIndex]

        return random.choice(self.moves)


# ============================================================
# CIRCLE 9: TREACHERY - LUCIFER
# ============================================================

class lucifer:

    def __init__(self, moves, copyProbability=0.35):
        self.moves = moves
        self.copyProbability = copyProbability
        self.lastAgentChoice = None
        self.lastOwnChoice = None

    def make_throw(self, lastAgentChoice=None):
        if lastAgentChoice is not None:
            self.lastAgentChoice = lastAgentChoice

        canCopy = (
            self.lastAgentChoice is not None
            and self.lastOwnChoice != self.lastAgentChoice
        )

        if canCopy and random.random() < self.copyProbability:
            choice = self.lastAgentChoice
        else:
            choice = random.choice(self.moves)

        self.lastOwnChoice = choice
        return choice


# ============================================================
# FUNNEL MAP OF DANTE'S INFERNO
# ============================================================

def show_inferno_funnel(currentCircleIndex):

    circleNames = [
        "1. Limbo",
        "2. Lust",
        "3. Gluttony",
        "4. Greed",
        "5. Wrath",
        "6. Heresy",
        "7. Violence",
        "8. Fraud",
        "9. Treachery"
    ]

    circleColors = [
        "#8B0000",
        "#B22222",
        "#A0522D",
        "#DAA520",
        "#556B2F",
        "#8B008B",
        "#2F4F4F",
        "#4B0082",
        "#00008B"
    ]

    fig, ax = plt.subplots(figsize=(8, 10))

    topWidth = 10.0
    bottomWidth = 1.0
    topY = 0.0
    bottomY = -18.0

    circleHeight = (topY - bottomY) / len(circleNames)

    for index, circleName in enumerate(circleNames):
        progressTop = index / len(circleNames)
        progressBottom = (index + 1) / len(circleNames)

        topRingWidth = (
            topWidth - (topWidth - bottomWidth) * progressTop
        )
        bottomRingWidth = (
            topWidth - (topWidth - bottomWidth) * progressBottom
        )

        ringTopY = topY - circleHeight * index
        ringBottomY = ringTopY - circleHeight

        ringPoints = [
            (-topRingWidth / 2, ringTopY),
            (topRingWidth / 2, ringTopY),
            (bottomRingWidth / 2, ringBottomY),
            (-bottomRingWidth / 2, ringBottomY)
        ]

        ring = Polygon(
            ringPoints,
            closed=True,
            facecolor=circleColors[index],
            edgecolor="black",
            linewidth=1.5,
            alpha=0.85
        )

        ax.add_patch(ring)

        middleY = (ringTopY + ringBottomY) / 2

        if index == currentCircleIndex:
            ax.text(
                0,
                middleY,
                f"{circleName}\n\nYOU ARE HERE",
                ha="center",
                va="center",
                color="yellow",
                fontsize=12,
                fontweight="bold",
                bbox={
                    "facecolor": "black",
                    "alpha": 0.75,
                    "edgecolor": "yellow",
                    "boxstyle": "round,pad=0.4"
                }
            )

        else:
            ax.text(
                0,
                middleY,
                circleName,
                ha="center",
                va="center",
                color="white",
                fontsize=11,
                fontweight="bold"
            )

    ax.text(
        0,
        bottomY - 1.2,
        "LUCIFER",
        ha="center",
        va="center",
        color="red",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlim(-6, 6)
    ax.set_ylim(bottomY - 2.5, topY + 1)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.title(
        "Dante's Inferno\nYour Current Circle",
        fontsize=16,
        fontweight="bold"
    )

    plt.tight_layout()

    fileName = f"inferno_funnel_circle_{currentCircleIndex + 1}.png"
    plt.savefig(fileName, dpi=150)

    try:
        plt.show()
    except Exception:
        pass

    plt.close(fig)


# ============================================================
# WIN-RATE AND RESULT GRAPHS
# ============================================================

def show_circle_graph(
    circleName,
    godName,
    roundResults,
    runningWinRate,
    winThreshold
):

    safeCircleName = circleName.replace(" ", "_")
    safeGodName = godName.replace(" ", "_")

    rounds = range(1, len(roundResults) + 1)

    # GRAPH 1: RUNNING WIN RATE

    plt.figure(figsize=(10, 5))

    plt.plot(
        rounds,
        runningWinRate,
        label="Your running win rate",
        color="royalblue",
        linewidth=2
    )

    plt.axhline(
        y=winThreshold * 100,
        color="red",
        linestyle="--",
        label=f"Required win rate: {winThreshold * 100:.0f}%"
    )

    plt.title(f"{circleName}: Your journey against {godName}")
    plt.xlabel("Round")
    plt.ylabel("Win rate (%)")
    plt.ylim(0, 100)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    winRateFileName = f"{safeCircleName}_{safeGodName}_win_rate.png"
    plt.savefig(winRateFileName, dpi=150)

    try:
        plt.show()
    except Exception:
        pass

    plt.close()


# ============================================================
# PLAYER STATUS
# ============================================================

def show_status(playerState, circle):
    print("\n" + "=" * 60)
    print("DANTE'S INFERNO")
    print("=" * 60)

    print(f"Current circle: {circle['name']}")
    print(f"God: {circle['god']}")
    print(f"Health: {playerState['health']}/100")
    print(f"Souls: {playerState['souls']}")
    print(f"Total wins: {playerState['totalWins']}")

    print("\nCircle rule:")
    print(circle["specialRule"])

    print("=" * 60)


# ============================================================
# SOUL SHOP
# ============================================================

def buy_threshold_boost(playerState, circle, baseThreshold=None, winRate=0):
    """
    Lets the player spend souls after losing a circle.

    Every 25 souls reduces the required win rate by 1 percentage point.
    The player can reduce it by up to 5 percentage points.

    The player can also buy Divine Favor, which automatically wins
    the final 100 rounds of the next attempt.
    """

    originalThreshold = (
        baseThreshold
        if baseThreshold is not None
        else circle["winThreshold"]
    )

    thresholdBoost = 0

    while True:

        currentThreshold = max(
            0.05,
            originalThreshold - thresholdBoost / 100
        )

        print("\n" + "=" * 40)
        print("SOUL SHOP")
        print(f"Current health: {playerState['health']}/100")
        print(f"Current souls: {playerState['souls']}")
        print(f"Your previous win percentage: {winRate:.2f}%")
        print(f"Current win threshold: {currentThreshold * 100:.1f}%")
        print("=" * 40)

        print("1. Lower your win threshold by 1 percentage point - 25 souls")
        print("2. Lower your win threshold by 5 percentage points - 100 souls")
        print("3. Heal 10 health - 15 souls")
        print("4. Automatically win the final 100 rounds - 50 souls")
        print("Press Enter to leave the soul shop")

        choice = input("Choose 1-4 or press Enter: ")

        if choice == "":
            print("You leave the soul shop.")
            break

        elif choice == "1":
            if playerState["souls"] >= 25 and thresholdBoost < 5:
                playerState["souls"] -= 25
                thresholdBoost += 1

                print(
                    "Your win threshold has been lowered by "
                    "1 percentage point."
                )
            else:
                print(
                    "You cannot afford that option, or the maximum "
                    "threshold reduction has been reached."
                )

        elif choice == "2":
            if playerState["souls"] >= 100 and thresholdBoost == 0:
                playerState["souls"] -= 100
                thresholdBoost += 5

                print(
                    "Your win threshold has been lowered by "
                    "5 percentage points."
                )
            else:
                print(
                    "You cannot afford that option, or you have "
                    "already purchased a threshold reduction."
                )

        elif choice == "3":
            if playerState["souls"] >= 15:
                playerState["souls"] -= 15
                playerState["health"] = min(
                    100,
                    playerState["health"] + 10
                )
                print("You healed 10 health.")
            else:
                print("You do not have enough souls to heal.")

        elif choice == "4":
            if playerState["souls"] >= 50:
                playerState["souls"] -= 50
                playerState["nextAutoWinRounds"] = (
                    playerState.get("nextAutoWinRounds", 0) + 100
                )

                print(
                    "Divine Favor purchased. "
                    "Your next attempt will automatically win "
                    "its final 100 rounds."
                )
            else:
                print("You do not have enough souls for Divine Favor.")

        else:
            print("Invalid choice. Please choose 1, 2, 3, 4 or press Enter.")

    return thresholdBoost


# ============================================================
# DANTE'S CIRCLES OF HELL
# ============================================================

circles = [
    {
        "name": "Limbo",
        "god": "Charon",
        "description": "You enter Limbo, where virtuous souls who died without baptism dwell in quiet sorrow. No flames burn here, but you can never reach the light beyond. Charon, the ferryman, waits with one unchanging move.",
        "specialRule": "Charon chooses one move at the start and uses that same move for every round.",
        "opponent": charon,
        "games": 1000,
        "winThreshold": 0.97
    },
    {
        "name": "Lust",
        "god": "Minos",
        "description": "You descend into the second circle, where a ceaseless storm hurls the lustful through the darkness. Minos judges the damned and changes his judgment after five hundred rounds. Watch closely, traveler, or the wind will carry you away.",
        "specialRule": "Minos uses his first move for the first 500 rounds, then switches to his last move for every round afterward.",
        "opponent": minos,
        "games": 1000,
        "winThreshold": 0.95
    },
    {
        "name": "Gluttony",
        "god": "Cerberus",
        "description": "You reach the freezing rain of Gluttony. The gluttonous lie in filthy slush while Cerberus, the three-headed hound, barks above them. His hunger follows a rhythm: sometimes predictable, sometimes savage.",
        "specialRule": "On even rounds, Cerberus always plays paper. On odd rounds, he plays rock 40% of the time and scissors 60% of the time.",
        "opponent": cerberus,
        "games": 1000,
        "winThreshold": 0.65
    },
    {
        "name": "Greed",
        "god": "Plutus",
        "description": "You enter the fourth circle, where hoarders and wasteful souls push enormous weights against one another forever. Plutus guards this place with a strong, repeating hunger for one move—though he does not reveal it at once.",
        "specialRule": "Plutus plays scissors on the first round. After that, he plays paper 70% of the time and rock 30% of the time.",
        "opponent": plutus,
        "games": 1000,
        "winThreshold": 0.70
    },
    {
        "name": "Wrath",
        "god": "Phlegyas",
        "description": "You stand beside the black waters of the Styx. The wrathful tear at one another on its surface, while the sullen gurgle beneath the mud. Phlegyas ferries souls across, but his choices offer you no pattern to seize.",
        "specialRule": "Phlegyas chooses rock, paper, or scissors completely at random each round.",
        "opponent": phlegyas,
        "games": 1000,
        "winThreshold": 0.40
    },
    {
        "name": "Heresy",
        "god": "The Furies",
        "description": "You pass through the iron walls of Dis into Heresy. Heretics lie in burning tombs, and the Furies circle above them. Their moves return again and again in a fixed order; learn the rhythm before it consumes you.",
        "specialRule": "The Furies repeat the sequence rock, paper, scissors over and over.",
        "opponent": furies,
        "games": 1000,
        "winThreshold": 0.90
    },
    {
        "name": "Violence",
        "god": "The Minotaur",
        "description": "You enter the seventh circle, where the violent suffer in boiling blood, a thorny forest, and burning sand. The Minotaur stalks these rings in a repeating pattern: two moves of one kind, then two of another, then two more.",
        "specialRule": "The Minotaur repeats the sequence rock, rock, paper, paper, scissors, scissors.",
        "opponent": minotaur,
        "games": 1000,
        "winThreshold": 0.90
    },
    {
        "name": "Fraud",
        "god": "The Malebranche",
        "description": "You descend into Malebolge, the ten ditches of Fraud. The Malebranche seem random, yet a hidden preference changes every hundred rounds. Trust neither their words nor their apparent chance.",
        "specialRule": "The Malebranche choose a favorite move every 100 rounds. They play that favorite 40% of the time and choose randomly otherwise.",
        "opponent": malebranche,
        "games": 1000,
        "winThreshold": 0.55
    },
    {
        "name": "Treachery",
        "god": "Lucifer",
        "description": "You arrive at Cocytus, the frozen lake of Treachery. Lucifer waits at its center, chewing upon the greatest traitors of history. He copies your previous choice more often than not—betray your own habits, or he will betray you.",
        "specialRule": "Lucifer copies your previous move with 35% probability, but only if it was different from his own previous move. Otherwise, he chooses randomly.",
        "opponent": lucifer,
        "games": 1000,
        "winThreshold": 0.20
    }
]


# ============================================================
# CALIBRATE THE THRESHOLD FROM THE AGENT'S ACTUAL PERFORMANCE
# ============================================================

def estimate_win_rate(circle, playerState, nGames, trials=3):

    total_wins = 0
    total_games = 0

    for _ in range(trials):
        practice_opponent = circle["opponent"](choices)

        practice_agent = organism(
            choices,
            expert_window=playerState["expertWindow"],
            select_window=30,
            warmup=6
        )

        for _ in range(nGames):
            agent_choice = practice_agent.makeChoice()

            try:
                opponent_choice = practice_opponent.make_throw(agent_choice)
            except TypeError:
                opponent_choice = practice_opponent.make_throw()

            result = det_win(agent_choice, opponent_choice)
            practice_agent.processFeedback(result)

            if result == 1:
                total_wins += 1

            total_games += 1

    return total_wins / total_games if total_games else 0.0


# ============================================================
# PLAY THROUGH THE CIRCLES
# ============================================================

def play_circle(circle, playerState, penaltyRounds=0):

    circleName = circle["name"]
    godName = circle["god"]
    opponentClass = circle["opponent"]
    normalGames = circle["games"]

    nGames = max(1, normalGames - penaltyRounds)

    # Apply any extra rounds purchased in the soul shop.
    roundBonus = playerState.pop("nextRoundBonus", 0)
    nGames += roundBonus

    estimatedWinRate = estimate_win_rate(
        circle,
        playerState,
        nGames,
        trials=3
    )

    thresholdMargin = 0.02

    calibratedThreshold = max(
        0.05,
        min(0.99, estimatedWinRate + thresholdMargin)
    )

    thresholdBoost = playerState.pop("nextThresholdBoost", 0)

    # The shop reduction is subtracted from the threshold.
    winThreshold = max(
        0.05,
        calibratedThreshold - thresholdBoost / 100
    )

    opponent = opponentClass(choices)

    requiredWins = int(nGames * winThreshold)

    agent = organism(
        choices,
        expert_window=playerState["expertWindow"],
        select_window=30,
        warmup=6
    )

    currentCircleIndex = next(
        index
        for index, currentCircle in enumerate(circles)
        if currentCircle["name"] == circleName
    )

    show_inferno_funnel(currentCircleIndex)

    # Combined status and circle introduction screen.
    show_status(playerState, circle)

    print(f"Entering Circle {circleName}.")
    print(f"You must fight: {godName}.")
    print(circle["description"])
    print(f"Games: {nGames}")

    if roundBonus > 0:
        print(f"Extra rounds purchased: {roundBonus}")

    print(f"Required wins: {requiredWins}")
    print(f"Win threshold: {winThreshold * 100:.1f}%")
    print(f"Threshold reduction: {thresholdBoost}%")
    print("=" * 60)

    wait_for_enter()

    agentWins = 0
    draws = 0
    opponentWins = 0

    roundResults = []
    runningWinRate = []

    # Divine Favor: automatically win the final rounds.
    autoWinRounds = playerState.pop("nextAutoWinRounds", 0)
    autoWinRounds = min(autoWinRounds, nGames)
    normalRounds = nGames - autoWinRounds

    for game in range(nGames):

        if game < normalRounds:
            agentChoice = agent.makeChoice()

            try:
                opponentChoice = opponent.make_throw(agentChoice)
            except TypeError:
                opponentChoice = opponent.make_throw()

            result = det_win(agentChoice, opponentChoice)
            agent.processFeedback(result)

        else:
            # Divine Favor: automatically win the final rounds.
            result = 1

        roundResults.append(result)

        if result == 1:
            agentWins += 1
            playerState["totalWins"] += 1

            # Each win gives 0.05 soul.
            # Every 50 wins gives one bonus soul.
            playerState["souls"] += 0.05

            if agentWins % 50 == 0:
                playerState["souls"] += 1

        elif result == 0:
            draws += 1

        else:
            opponentWins += 1

        runningWinRate.append(agentWins / (game + 1) * 100)

    winRate = agentWins / nGames * 100
    drawRate = draws / nGames * 100
    lossRate = opponentWins / nGames * 100

    print(f"Results against {godName}:")
    print(f"  Wins: {agentWins} ({winRate:.2f}%)")
    print(f"  Draws: {draws} ({drawRate:.2f}%)")
    print(f"  Losses: {opponentWins} ({lossRate:.2f}%)")
    print(f"  Souls collected in this circle: {playerState['souls']}")
    print(f"  Health remaining: {playerState['health']}/100")

    show_circle_graph(
        circleName,
        godName,
        roundResults,
        runningWinRate,
        winThreshold
    )

    if agentWins >= requiredWins:

        print(f"You defeated {godName} and may continue.")

        playerState["health"] = min(
            100,
            playerState["health"] + 10
        )

        print(
            f"You recover 10 health. "
            f"Health is now {playerState['health']}/100."
        )

        return True, 0

    # Battle failure screen.
    print("\n" + "=" * 60)
    print("BATTLE FAILURE")
    print("=" * 60)
    print(f"You failed to defeat {godName}.")
    print("Your opponent has survived the battle.")
    print("You must decide how to prepare for another attempt.")
    print("=" * 60)

    wait_for_enter()

    # The previous win percentage is displayed in the soul shop,
    # directly above the current win threshold.
    playerState["nextThresholdBoost"] = buy_threshold_boost(
        playerState,
        circle,
        calibratedThreshold,
        winRate
    )

    # Treachery has only one retry.
    if circleName == "Treachery" and penaltyRounds > 0:
        print("Lucifer has defeated you again.")
        print("You die in Treachery and must restart from the beginning.")
        return False, -1

    input("Press Enter to continue to the next circle: ")

    print("You retry this circle, but it now has 100 fewer rounds.")
    print("You lose 20 health because you were wounded in battle.")

    playerState["health"] -= 20

    if playerState["health"] <= 0:
        print("Your health has reached zero.")
        return False, -1

    return False, 100


# ============================================================
# GAME OVER
# ============================================================

def show_game_over(playerState, circle):

    print("\n" + "=" * 60)
    print("YOU HAVE DIED")
    print("=" * 60)

    print(f"You died in: {circle['name']}")
    print(f"You were defeated by: {circle['god']}")
    print(f"Total wins: {playerState['totalWins']}")
    print(f"Souls collected: {playerState['souls']}")
    print(f"Health remaining: {playerState['health']}/100")

    print("=" * 60)


# ============================================================
# VICTORY
# ============================================================

def show_victory(playerState):

    finalScore = (
        playerState["souls"]
        + playerState["health"]
        + playerState["totalWins"]
    )

    print("\n" + "=" * 60)
    print("ASCENSION COMPLETE")
    print("=" * 60)

    print("Circles conquered: 9/9")
    print(f"Total wins: {playerState['totalWins']}")
    print(f"Souls collected: {playerState['souls']}")
    print(f"Health remaining: {playerState['health']}/100")
    print(f"Final score: {finalScore}")

    print("\nYou have escaped the Inferno")
    print("and become a small god of the underworld.")

    print("=" * 60)


# ============================================================
# MAIN GAME
# ============================================================

def play_dantes_inferno():

    circleIndex = 0
    penaltyRounds = 0

    playerState = {
        "health": 100,
        "souls": 0,
        "totalWins": 0,
        "expertWindow": 100,
        "nextThresholdBoost": 0,
        "nextRoundBonus": 0,
        "nextAutoWinRounds": 0
    }

    while circleIndex < len(circles):

        circle = circles[circleIndex]

        survived, newPenalty = play_circle(
            circle,
            playerState,
            penaltyRounds
        )

        if newPenalty == -1:

            show_game_over(playerState, circle)

            restart = input(
                "Do you want to begin your descent again? (yes/no): "
            )

            if restart.lower() in ["yes", "y"]:
                play_dantes_inferno()
            else:
                print("Your soul remains trapped in Hell.")

            return

        if survived:
            input("Press Enter to continue to the next circle: ")
            circleIndex += 1
            penaltyRounds = 0

        else:
            penaltyRounds = newPenalty

    show_victory(playerState)


# ============================================================
# START THE GAME
# ============================================================

if __name__ == "__main__":
    play_dantes_inferno()
