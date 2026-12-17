"""Live HER coach: watches the enhanced trace while the agent plays and, whenever
no points are being scored, escalates through four kinds of intervention:

  level 1  explore:  raise temperature and curiosity (BASE_TEMP, CURIOSITY_KAPPA)
  level 2  prompt:   rewrite the strategy part of prompts bound to alphabet
                     symbols (QUESTION's instructions, the STUCK/LOOP hint lines)
  level 3  alphabet: apply alphabet edits (macros mined by HER, or proposed by the
                     trainer LLM) so the agent gets new commands
  level 4  goal:     switch the HER goal handed to the prompt (e.g. SCORE_UP ->
                     SCREEN_NEW -> LEAVE) so relabelled data matches what is reachable

A SCORE_UP resets the drought counter and cools everything back down over a few
turns. Every intervention is itself written to the trace (COACH_* symbols), so
the monitor and later analysis see exactly what the coach changed and when.

Why not temperature alone: in v2, cavebots already ran at mean temperature
1.16-1.38 (cap 1.5) and sent Drex's top option only 8-12% of the time, yet the
screen stayed unchanged for up to 24 turns. Flat temperature spreads mass over
~190 click targets; curiosity has to be *directed* (untried inputs, unseen
screens, a different action family), which is what levels 2-4 do.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from alphabet import Alphabet, SymbolDef, AlphabetEditRefused

COACH_SYMBOLS = ["COACH_TEMP", "COACH_CURIOSITY", "COACH_PROMPT", "COACH_ALPHABET",
                 "COACH_GOAL", "COACH_RESET"]

# The option grammar Drex needs to parse its labels. Locked: the coach cannot edit it.
GRAMMAR = ("hold X holds key X until your next choice, and choosing it again presses it again. "
           "tap X presses key X once and lets go. click X% Y% clicks X% across and Y% down the screen. "
           "wait lets go of every key and button. right-click X% Y% clicks with the right button. "
           "fire at X% Y% aims there and holds the left mouse button until your next choice, without "
           "changing held keys. drag X% Y% D drags from there a short way in direction D. "
           "nudge X presses X for 150 ms. burst X and Y holds both for 200 ms. "
           "The images are frames about 0.6, 0.4 and 0.2 seconds apart, oldest first; the last image "
           "is the current screen. Use them to judge where things are moving.")


@dataclass
class PromptBook:
    """Prompt text bound to alphabet symbols. Only the strategy text is editable."""
    version: int = 1
    strategy: dict = field(default_factory=lambda: {
        "QUESTION": "You are playing the video game in the image. Choose the input that best "
                    "makes progress in the game.",
        "STUCK": "Warning: the screen has not changed for {n} turns; try a different input.",
        "LOOP": "",
        "GOAL": "Current goal: {goal}.",
    })
    log: list = field(default_factory=list)

    def edit(self, symbol: str, text: str, author: str = "coach") -> int:
        if symbol not in self.strategy:
            raise AlphabetEditRefused(f"no prompt bound to {symbol}")
        if len(text) > 600:
            raise AlphabetEditRefused("prompt edit too long")
        self.strategy[symbol] = text
        self.version += 1
        self.log.append({"version": self.version, "symbol": symbol, "text": text, "author": author})
        return self.version

    def instructions(self) -> str:
        return self.strategy["QUESTION"] + " " + GRAMMAR

    def state_lines(self, flags: dict) -> list[str]:
        out = []
        if flags.get("goal"):
            out.append(self.strategy["GOAL"].format(goal=flags["goal"]))
        if flags.get("stuck_n", 0) >= 2 and self.strategy["STUCK"]:
            out.append(self.strategy["STUCK"].format(n=flags["stuck_n"]))
        if flags.get("loop_action") and self.strategy["LOOP"]:
            out.append(self.strategy["LOOP"].format(action=flags["loop_action"]))
        return out


@dataclass
class Knobs:
    temperature: float = 0.25          # BASE_TEMP in GGA-DM-E05
    curiosity_kappa: float = 0.45      # CURIOSITY_KAPPA
    repeat_penalty: float = 0.35       # REPEAT_PENALTY
    max_temp: float = 1.5
    max_kappa: float = 1.5


class Coach:
    def __init__(self, alphabet: Alphabet, prompts: PromptBook, knobs: Knobs | None = None,
                 game: str | None = None,
                 drought_turns: int = 6, step_turns: int = 4, cool_turns: int = 3,
                 goal_ladder=("SCORE_UP", "SCREEN_NEW", "LEAVE")):
        self.a, self.p, self.game = alphabet, prompts, game
        self.k0 = knobs or Knobs()
        self.k = Knobs(**vars(self.k0))
        for s in COACH_SYMBOLS:
            if s not in self.a.symbols:
                self.a.symbols[s] = SymbolDef(s, "outcome", s.lower(), author="enhancer")
        self.drought_turns, self.step_turns, self.cool_turns = drought_turns, step_turns, cool_turns
        self.goal_ladder = list(goal_ladder)
        self.goal = self.goal_ladder[0]
        self.since_score = 0
        self.level = 0
        self.pending_edits: list[dict] = []   # macros from HER mining / trainer LLM
        self.events: list[tuple[int, str, str]] = []
        self.baseline_question = self.p.strategy["QUESTION"]
        self.level_2_done = False

    def offer_edits(self, edits: list[dict]):
        """Queue alphabet edits; macros mined in another game are ignored."""
        self.pending_edits.extend(e for e in edits if e.get("game") in (None, self.game))

    def _log(self, turn, sym, what):
        self.events.append((turn, sym, what))
        return sym

    def observe(self, turn: int, outcome_symbols: list[str], recent_actions: list[str]) -> list[str]:
        """Call once per turn with the outcome symbols just emitted for the last action.
        Returns COACH_* symbols to append to the trace; read self.k / self.p / self.goal
        before building the next Drex question."""
        out = []
        if "SCORE_UP" in outcome_symbols or "LEVEL_UP" in outcome_symbols:
            self.since_score = 0
            if self.level > 0:
                self.level = 0
                self.goal = self.goal_ladder[0]
                if self.level_2_done:
                    self.p.edit("QUESTION", self.baseline_question, author="coach-reset")
                    self.p.edit("LOOP", "", author="coach-reset")
                    self.level_2_done = False
                out.append(self._log(turn, "COACH_RESET", "points scored: cool down, goal back to SCORE_UP"))
            return out
        self.since_score += 1
        # cool knobs back toward baseline while no intervention is active
        if self.level == 0:
            self.k.temperature = max(self.k0.temperature, self.k.temperature - (self.k.temperature - self.k0.temperature) / self.cool_turns)
            self.k.curiosity_kappa = max(self.k0.curiosity_kappa, self.k.curiosity_kappa - (self.k.curiosity_kappa - self.k0.curiosity_kappa) / self.cool_turns)
        if self.since_score < self.drought_turns:
            return out
        want = 1 + (self.since_score - self.drought_turns) // self.step_turns
        while self.level < min(want, 4):
            self.level += 1
            if self.level == 1:
                self.k.temperature = min(self.k.max_temp, self.k.temperature + 0.35)
                self.k.curiosity_kappa = min(self.k.max_kappa, self.k.curiosity_kappa + 0.4)
                self.k.repeat_penalty = min(1.0, self.k.repeat_penalty + 0.25)
                out.append(self._log(turn, "COACH_TEMP", f"T={self.k.temperature:.2f}"))
                out.append(self._log(turn, "COACH_CURIOSITY", f"kappa={self.k.curiosity_kappa:.2f}"))
            elif self.level == 2:
                fam = sorted({a.split(" ")[0] for a in recent_actions[-6:]})
                self.p.edit("QUESTION",
                    "You are playing the video game in the image. No points have been scored for "
                    f"{self.since_score} turns, so what you have been doing is not working. Choose an "
                    f"input of a different kind than {', '.join(fam) or 'before'}: one that is untried "
                    "on this screen, or that moves toward something you have not touched yet.")
                self.p.edit("LOOP", "You chose '{action}' several times in a row without effect; do not choose it now.")
                self.level_2_done = True
                out.append(self._log(turn, "COACH_PROMPT", f"QUESTION+LOOP prompt v{self.p.version}"))
            elif self.level == 3:
                applied = []
                while self.pending_edits and len(applied) < 2:
                    e = self.pending_edits.pop(0)
                    try:
                        self.a.propose(e, author="coach"); applied.append(e["name"] if "name" in e else e["op"])
                    except AlphabetEditRefused:
                        pass
                out.append(self._log(turn, "COACH_ALPHABET", f"alphabet v{self.a.version} +{applied}"))
            elif self.level == 4:
                i = min(len(self.goal_ladder) - 1, self.goal_ladder.index(self.goal) + 1)
                self.goal = self.goal_ladder[i]
                out.append(self._log(turn, "COACH_GOAL", f"goal -> {self.goal}"))
        # keep pushing exploration while the drought lasts
        if self.level >= 1 and (self.since_score - self.drought_turns) % self.step_turns == 0:
            self.k.temperature = min(self.k.max_temp, self.k.temperature + 0.15)
            self.k.curiosity_kappa = min(self.k.max_kappa, self.k.curiosity_kappa + 0.15)
        return out
