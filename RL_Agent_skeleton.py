"""
For the first task of this weeks module you will have to program an agent which is able to learn without knowing the rules of the game it is playing.
The following three things are certain.
1. Both the opponent and the agent have the same finite answer possibilities. (These are known/told at game start.)
2. Both parties have equal winning chances.
 For example imagine rock, paper, sissors: both parties can only choose one of the three choices 
 (No one is able to select something outside of the known possibilities and therefore cheat)
 Rock against paper will lead to loss of the party that threw rock independent of who did it. (equal chance of winning)
3. The opponent will certainly have a strong or mild global bias. 
So, global in this case means that there is a choice that gets picked more than others for n towards infinity.
"""
# import random
#
# class experts:
#
#     def __init__(self):
#
#
# class organism:
#
#     def __init__(self, possibleChoices):
#         self.possibleChoices = possibleChoices
#
#     def makeChoice(self): # this function returns the choice of the agent
#         choice = random.choice(self.possibleChoices)
#         return choice
#     # save this choice
#
#     def processFeedback(self, result): # "result" is going to be a value determining draw, win, loss | your agent should learn via reinforcement learning.
#        pass
"""
Each Expert watches one kind of situation (its "context") and learns
which choice has earned the best results there over the last rounds.

Each round the organism:
  1. asks every expert for a proposal,
  2. follows the expert whose proposals did best over the last 30 scored rounds,
  3. after the result arrives, lets every expert learn and scores the ones
     whose proposal matched the played choice.
"""
import random
from collections import defaultdict, deque

# settings: all tunable values in one place
EXPERT_WINDOW = 100      # rounds each expert remembers
SELECT_WINDOW = 30       # rounds used to score an expert
MIN_OBSERVATIONS = 5     # results a choice needs before it counts as known
SWITCH_MARGIN = 0.15     # how much better another expert must be to take over

# 1 context has limited amount of rows: alberta has 2 rows ( odd rounds & even rounds )
# for each possible choice each row holds a cell which contains how often each choice was thrown and the results of this --> average performance)

class Cell:
    """Results of one choice in one context (within the window)."""
    #A cell answers one question: "In this context, how well has this choice done?"
    def __init__(self):
        self.total = 0      # sum of the results (1, 0, -1) of this choice
        self.count = 0      # how often this choice was thrown

    def average(self):
        return self.total / self.count


# extra class for the different predictors
class Expert:
    # Learns: 'in this context, which of my choices gives the best result?'
    # Uses only the last `window` rounds. Too little data for a context -> no proposal

    def __init__(self, name, ctx_fn, choices, window):
        self.name = name
        self.ctx_fn = ctx_fn    # Context function depending on different biases
        self.choices = choices  # These store the arguments on the object so the other methods (propose, learn) can use them later
        self.max_len = window   # stores window size
        self.recent_rounds = deque()  # This is an empty queue that will hold the last rounds in order, each as (context, my_choice, result);
        # queue exists only so the expert knows what exactly to forget when a round leaves the window
        self.stats = defaultdict(lambda: {c: Cell() for c in choices})  # stats[context][choice] = Cell(total, count)

    # code for the minimum observations --> what to do if there are none etc.
    def propose(self, context, min_observations=MIN_OBSERVATIONS):
        # first, the rows get sorted into known and unknown choices
        row = self.stats[context]
        # row looks like {"rock": Cell, "paper": Cell, "scissors": Cell}. If the context was never seen, the defaultdict creates a row of zeros
        # only choices with at least min_observations results inside the window count as known
        known = {c: row[c].average() for c in self.choices if row[c].count >= min_observations}  # if row count over min observation, choice is known
        unknown = [c for c in self.choices if row[c].count < min_observations]  # fewer than min_observations (including 0) counts as unknown

        if not known:
            return None  # If no choice has enough observations, the expert has no basis for a recommendation. It returns None, and the organism ignores this expert for this round

    # only the known choices are able to propose anything

        best = max(known.values())

        chance = 1 / len(self.choices)  # chance if a random choice is thrown 1 / 3 (choices) in this instance
        if best <= chance and unknown:  # best known choice is not better than guessing --> test an unknown choice
            return random.choice(unknown)

        return random.choice([c for c in known if known[c] == best])  # all known choices whose average equals the best, pick one at random; should be only 1 choice but if tie, organism would favour the first option without it

    # code for the window
    def learn(self, context, choice, result):
        self.recent_rounds.append((context, choice, result))  # The round is added to the end of the queue, oldest round in the window is at the front of the queue
        cell = self.stats[context][choice]
        cell.total += result  # adds the result to the sum
        cell.count += 1       # adds +1 for the choice thrown

        if len(self.recent_rounds) > self.max_len:  # window full: forget the oldest round
            old_context, old_choice, old_result = self.recent_rounds.popleft()  # front of the queue gets popped
            old_cell = self.stats[old_context][old_choice]
            old_cell.total -= old_result  # removes the popped result from the sum
            old_cell.count -= 1           # removes 1 count from the choice thrown


class organism:

    def __init__(self, possibleChoices, expert_window=EXPERT_WINDOW, select_window=SELECT_WINDOW,
                 warmup=None):
        self.possibleChoices = possibleChoices  # Stores the list of moves so that other methods can use it
        self.warmup = warmup if warmup is not None else 2 * len(possibleChoices)  # fixed, non-repeating random phase at the start (the first 6 rounds, triggered by the round counter) so that every choice gets tried once --> after warmup there are random rounds until at least one expert has enough observations
        self.untried = []         # empty list used during the warm-up --> filled with all choices and then drawn from without replacement
        self.t = 0                # round counter t is the rounds
        self.my_hist = []         # list of all choices the organism has played so far
        self.res_hist = []        # all results (1, 0, -1) so far, in the same order
        self.pending = None       # slot to hold the data of the round currently in progress --> makeChoice fills it with (keys, proposals, choice) --> used in processFeedback after the result is there
        self.followed_expert = None  # name of the expert that was followed in the last round where one was followed --> None because no expert is active yet

        # The functions run once per round at the start of makeChoice; if the situation can't be determined yet, the function returns None and the expert sits out that round
        ctx = {
            "kevin_hildegard": lambda: (),  # one fixed context: a global bias (kevin, hildegard; norbert has none)
            "alberta": lambda: self.t % 2,  # even/odd rounds
            "detlef": lambda: self.t % 3,  # 3-step cycle
            "bernd": lambda: self.t % 6,  # 6-step cycle (rock, rock, paper, paper, scissors, scissors)

            # no bot of its own (generic patterns that depend on history)
            "last_result": lambda: self.res_hist[-1] if self.res_hist else None,
            "last_choice": lambda: self.my_hist[-1] if self.my_hist else None,
            "last_choice+result": lambda: (self.my_hist[-1], self.res_hist[-1]) if self.my_hist else None,
            "last_2_choices": lambda: tuple(self.my_hist[-2:]) if len(self.my_hist) >= 2 else None,
            "last_2_results": lambda: tuple(self.res_hist[-2:]) if len(self.res_hist) >= 2 else None,
            "round_mod_4": lambda: self.t % 4,
        }


        # dictionary comprehension. ctx.items() gives pairs (name, function). For each pair, one Expert object is created with that name, that context function, the list of choices and the window size.
        # {"global": Expert(...), "last_result": Expert(...), ...}
        self.experts = {name: Expert(name, ctx_fn, possibleChoices, expert_window)
                        for name, ctx_fn in ctx.items()}
        self.expert_rewards = {name: deque(maxlen=select_window) for name in ctx}

    def _score(self, name):
        # "How good has this expert's advice been recently?" It returns the average result of the expert's last scored rounds, or None if it has no track record yet.
        rewards = self.expert_rewards[name]
        return sum(rewards) / len(rewards) if rewards else None  # if there are entries it returns the average result of the expert

    # ---------- makeChoice and its helpers ----------

    def makeChoice(self):
        keys = self._get_contexts()
        proposals = self._get_proposals(keys)

        if self.t < self.warmup:  # if round number is smaller than warmup
            choice = self._warmup_choice()
        else:
            choice = self._decide(proposals)

        self.pending = (keys, proposals, choice)  # "save this choice"
        return choice

    def _get_contexts(self):
        # for name, expert in expert items --> every expert tells its current situation (None if it can't be determined yet)
        return {name: expert.ctx_fn() for name, expert in self.experts.items()}

    def _get_proposals(self, keys):
        # every expert with enough data for its current context makes a proposal
        proposals = {}
        for name, expert in self.experts.items():
            if keys[name] is None:  # e.g. last_2_choices if there are no 2 rounds yet, or last_result if there isn't a last round
                continue
            proposal = expert.propose(keys[name])  # expert is asked and answer is stored
            if proposal is not None:  # None if there aren't enough observations
                proposals[name] = proposal
        return proposals

    def _warmup_choice(self):
        if not self.untried:  # if self.untried[] is empty
            self.untried = list(self.possibleChoices)  # fills self.untried[] with all possible choices, list creates a copy of that
        random_warmup = random.choice(self.untried)
        self.untried.remove(random_warmup)
        # index = random.randrange(len(self.untried))
        # len(self.untried) = number of objects in list
        # random.randrange(len) = one random index (max is not counted)
        return random_warmup  # pops the random index out of the list as the choice (e.g. rock at place 1, index is one, rock is played)
        #return random.choice(self.untried)

    def _decide(self, proposals):
        # after the warm-up: decision chain, first case that fits wins
        scores = self._scores_of(proposals)

        if scores:  # at least one expert made a proposal and has an average score
            return proposals[self._pick_expert(scores)]  # follows the proposal of this expert
        if "kevin_hildegard" in proposals:
            return proposals["kevin_hildegard"]
        if proposals:  # global did not propose anything --> random choice between the proposals
            return random.choice(list(proposals.values()))
        return random.choice(self.possibleChoices)  # nothing known yet (too few observations): random

    def _scores_of(self, proposals):
        scores = {}
        for name in proposals:
            score = self._score(name)
            if score is not None:
                scores[name] = score  # dictionary that holds name and average result
        return scores

    def _pick_expert(self, scores):
        # follow the best expert over its last 30 scored rounds,
        # but only switch if another one is clearly better
        best = max(scores.values())
        keep_current = (self.followed_expert in scores
                        and scores[self.followed_expert] >= best - SWITCH_MARGIN)  # current expert still has a proposal and is within the margin of the best

        if not keep_current:  # either there is currently no expert, the old expert has no proposal or is worse than another expert
            best_experts = [name for name in scores if scores[name] == best]
            self.followed_expert = random.choice(best_experts)  # random.choice so it doesn't favour the first one in the list

        return self.followed_expert  # decision is remembered for next round

    # ---------- processFeedback ----------

    def processFeedback(self, result):
        keys, proposals, choice = self.pending
        reward = 1 if result == 1 else 0  # only wins count

        for name, expert in self.experts.items():
            if keys[name] is not None:
                expert.learn(keys[name], choice, reward)

        for name, proposal in proposals.items():
            if proposal == choice:
                self.expert_rewards[name].append(reward)

        self.my_hist.append(choice)
        self.res_hist.append(result)  # contexts like last_result still see 1 / 0 / -1
        self.t += 1

# hello
# feedback loop which looks at the last 50 rounds and recalculates the best option each loop
# how to recognize patterns?
# class for "experts" where we store possibilities to predict
# --> organism chooses and switches between them like with predict by frequency & predict by markov