"""Hindsight Experience Replay over enhanced event traces.

A *goal* is an outcome symbol (or a GOAL:<name> symbol the trainer added) that
should occur within ``horizon`` turns. When the intended goal did not occur, the
turns are relabelled with goals that *did* occur later ("future" strategy of
Andrychowicz et al., 2017), so every segment yields positive examples.

Each example is a goal-conditioned choice question in the same shape Drex Max
reads (instructions, labels, state text, images by call id) plus a target
label and a weight, so it can train either a LoRA on Drex itself or a second
model whose option scores are mixed with Drex's (see learner.py).
"""
from __future__ import annotations

import random
import re
from collections import defaultdict
from dataclasses import dataclass

from enhance import Obs

GOAL_TEXT = {
    "SCREEN_NEW": "reach a screen you have not seen before",
    "SCORE_UP": "make the score go up",
    "LEVEL_UP": "reach the next level or floor",
    "LEAVE": "make the screen change (you are stuck)",
}
# outcomes that count as having achieved each goal
ACHIEVES = {
    "SCREEN_NEW": {"SCREEN_NEW"},
    "SCORE_UP": {"SCORE_UP"},
    "LEVEL_UP": {"LEVEL_UP"},
    "LEAVE": {"SCREEN_NEW", "SCREEN_REVISIT", "SCORE_UP", "LEVEL_UP"},
}
BAD = {"NO_CHANGE", "STUCK", "LOOP", "LIFE_LOST", "SCORE_DOWN"}


@dataclass
class Example:
    seed: int
    game: str
    call: int
    goal: str
    goal_text: str
    state_text: str
    target: str
    weight: float
    source: str        # "real" (goal was intended) | "hindsight"


def outcomes_by_turn(trace) -> dict[int, set[str]]:
    by = defaultdict(set)
    for sym, turn, _v in trace:
        if sym in BAD or any(sym in a for a in ACHIEVES.values()):
            by[turn].add(sym)
    return by


def goal_conditioned_state(state_text: str, goal: str, hint: str = "") -> str:
    g = GOAL_TEXT.get(goal, goal.replace("GOAL:", "").replace("_", " ").lower())
    s = f"Current goal: {g}.\n" + state_text
    return s + ("\n" + hint if hint else "")


def relabel(obs: list[Obs], trace, intended: str = "SCREEN_NEW", horizon: int = 4,
            k_future: int = 2, gamma: float = 0.8, rng: random.Random | None = None,
            neg_weight: float = -0.3) -> list[Example]:
    """obs: one game's observations in order. trace: its enhanced trace."""
    rng = rng or random.Random(0)
    out_t = outcomes_by_turn(trace)
    exs: list[Example] = []
    n = len(obs)
    for i, o in enumerate(obs):
        future = range(i, min(n, i + horizon))
        # 1) the intended goal, if it was reached within the horizon
        hit = next((j for j in future if out_t[obs[j].turn] & ACHIEVES.get(intended, {intended})), None)
        if hit is not None:
            exs.append(Example(o.seed, o.game, o.call, intended, GOAL_TEXT.get(intended, intended),
                               goal_conditioned_state(o.state_text, intended), o.chosen,
                               gamma ** (hit - i), "real"))
        # 2) hindsight goals: outcomes that actually happened at sampled future turns
        js = [j for j in future if out_t[obs[j].turn] - BAD]
        for j in rng.sample(js, min(k_future, len(js))):
            for sym in sorted(out_t[obs[j].turn] - BAD):
                goal = next((g for g, a in ACHIEVES.items() if sym in a and g != intended), None)
                if goal:
                    exs.append(Example(o.seed, o.game, o.call, goal, GOAL_TEXT[goal],
                                       goal_conditioned_state(o.state_text, goal), o.chosen,
                                       gamma ** (j - i), "hindsight"))
        # 3) an action followed immediately by NO_CHANGE/STUCK/LOOP is a negative for LEAVE
        if out_t[o.turn] & {"NO_CHANGE", "STUCK", "LOOP"}:
            exs.append(Example(o.seed, o.game, o.call, "LEAVE", GOAL_TEXT["LEAVE"],
                               goal_conditioned_state(o.state_text, "LEAVE"), o.chosen,
                               neg_weight, "hindsight"))
    return exs


def mine_macros(obs_by_game: dict, trace_by_game: dict, min_len: int = 2, max_len: int = 4,
                min_count: int = 2) -> list[dict]:
    """Propose macro symbols: action n-grams that ended in SCREEN_NEW/SCORE_UP at
    least ``min_count`` times. Returned as alphabet edits for the trainer to vet."""
    counts = defaultdict(int)
    for key, obs in obs_by_game.items():
        out_t = outcomes_by_turn(trace_by_game[key])
        acts = [o.chosen for o in obs]
        for i in range(len(obs)):
            if out_t[obs[i].turn] & {"SCREEN_NEW", "SCORE_UP", "LEVEL_UP"}:
                for L in range(min_len, max_len + 1):
                    if i - L + 1 >= 0:
                        gram = tuple(acts[i - L + 1:i + 1])
                        if len(set(gram)) > 1:
                            counts[(key[1], gram)] += 1
    edits = []
    for (game, gram), c in sorted(counts.items(), key=lambda kv: -kv[1]):
        if c >= min_count:
            name = "MACRO_" + "_".join(re.sub(r"[^A-Z0-9]", "", w.upper())[:10] for w in gram)
            edits.append({"op": "add_symbol", "name": name[:47], "kind": "macro",
                          "definition": list(gram), "game": game,
                          "note": f"{game}: led to progress {c}x"})
    return edits
