from RL_Agent_skeleton import organism
from RL_bias_Agents import *
import os
dir_path = os.path.dirname(os.path.realpath(__file__))
import os
cwd = os.getcwd()
print(cwd)

# Generate random opponent choices
n_games = 1000
player_wins = 0

choices = ["rock", "paper", "scissors"]
win_rules = {
    "rock": ["scissors"],  # rock beats scissors
    "paper": ["rock"],  # paper beats rock and well
    "scissors": ["paper"],  # scissors beats paper
}

'''
choices = ["fire", "water", "grass", "rock", "electric", "arcane"]

win_rules = {
    "fire":     ["grass", "electric"],     # 2 wins
    "water":    ["fire", "rock"],          # 2 wins
    "grass":    ["water", "rock"],         # 2 wins
    "rock":     ["electric", "arcane"],    # 2 wins
    "electric": ["water", "arcane"],       # 2 wins
    "arcane":   ["fire", "grass", "water"], # 3 wins → strictly stronger
}'''

import random

def det_win(player, opponent):
    if player == opponent:
        return 0
    elif opponent in win_rules[player]:
        return 1
    elif player in win_rules[opponent]:
        return -1
    else:
        # In case the win_rules are incomplete
        return 0  # Tie or undefined, treat as tie for safety

#def random_move():
#    for i in range(move_attempts):
#        player_move = random.choice(choices)
#        opponent_move = random.choice(choices)
#        if player_move == opponent_move:
#            print(f"Your move is {player_move}, opponent´s move is {opponent_move}. Tie!")
#            continue
#        elif opponent_move in win_rules[player_move]:
#            print(f"Your move is {player_move}, opponent´s move is {opponent_move}. You won!")
#            success_rate[player_move, opponent_move] += 1
#        elif player_move in win_rules[opponent_move]:
#            print(f"Your move is {player_move}, opponent´s move is {opponent_move}. You lost!")
#            success_rate[player_move, opponent_move] -= 1
#            continue

agent = organism(choices) # insert choices as list
bot = hildegard(choices) # kevin anna hildegard alberta detlef bernd norbert TODO change to specific BOT and let him select choice
bot_hildegard = hildegard(choices)


for game in range(1, n_games + 1):

    opp = bot_hildegard.make_throw()
    subject = agent.makeChoice()
    result = det_win(subject,opp)

    agent.processFeedback(result)
    if result == 1:  # only count wins of your agent
        player_wins += 1  # Count wins

win_rate = player_wins/ n_games *100

print("Win rate:", win_rate)
