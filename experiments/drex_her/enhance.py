"""Turn Drex call/decision records into an *outcome-bearing* event trace.

The v2 trace (drex_event_trace.csv) only records protocol events: a call was
made, a reply parsed, an action accepted. Nothing says whether the action did
anything, so the monitor accepts every run (8/8 in v2) while the public score
is 0.13. HER needs outcomes, so after each action we append outcome symbols
computed from the *next* observation.

Inputs per turn (an ``Obs``) come either from drex_calls.jsonl (offline replay,
see ``obs_from_calls_jsonl``) or from the live loop (call ``Enhancer.step``).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Iterable, Optional

from alphabet import Alphabet

ACT_KIND = {"wait": "ACT_WAIT", "hold": "ACT_HOLD", "tap": "ACT_TAP", "nudge": "ACT_MACRO",
            "burst": "ACT_MACRO", "click": "ACT_CLICK", "right-click": "ACT_CLICK",
            "fire": "ACT_FIRE", "drag": "ACT_DRAG", "macro": "ACT_MACRO"}


@dataclass
class Obs:
    seed: int
    game: str
    turn: int
    t: float
    chosen: str
    kind: str
    picked_top: bool
    accepted: bool
    game_over: bool
    screen_seen: Optional[int] = None        # times this screen hash was seen (1 = new)
    stagnant_turns: int = 0                  # consecutive turns without pixel change
    hud: dict = field(default_factory=dict)  # e.g. {"score": 5, "lives": 3, "floor": 1}
    menu: bool = False
    state_text: str = ""
    options: list = field(default_factory=list)
    call: int = -1


def obs_from_calls_jsonl(path: str) -> list[Obs]:
    recs = [json.loads(l) for l in open(path)]
    calls = {r["call"]: r for r in recs if r["record"] == "call"}
    labels = {}
    for r in recs:
        if r["record"] == "question":
            labels[(r["seed"], r["game"])] = r["labels"]
    out = []
    for r in recs:
        if r["record"] != "decision":
            continue
        c = calls[r["call"]]
        m = re.search(r"seen (\d+) times", c["state"])
        out.append(Obs(seed=r["seed"], game=r["game"], turn=r["turn"], t=r["game_time_s"],
                       chosen=r["chosen"], kind=r["kind"], picked_top=r["chosen"] == c["argmax"],
                       accepted=r["accepted"], game_over=r["game_over"],
                       screen_seen=int(m.group(1)) if m else 1,
                       stagnant_turns=r["stagnant_turns"], state_text=c["state"],
                       options=labels.get((r["seed"], r["game"]), []), call=r["call"]))
    return out


class Enhancer:
    """Online: feed observations in order; get symbols for the *previous* action."""

    def __init__(self, alphabet: Alphabet, stuck_k: int = 3, loop_k: int = 4):
        self.a = alphabet
        self.stuck_k, self.loop_k = stuck_k, loop_k
        self.prev: Optional[Obs] = None
        self.trace: list[tuple[str, int, int]] = []   # (symbol, turn, alphabet_version)
        self.run_len = 0

    def _emit(self, sym: str, turn: int):
        self.trace.append((sym, turn, self.a.version))
        # derived symbols: suffix match of the emitted stream against each pattern
        stream = [s for s, _, _ in self.trace]
        for name, pat in self.a.derived().items():
            if len(stream) >= len(pat) and stream[-len(pat):] == pat and name != sym:
                self.trace.append((name, turn, self.a.version))

    def outcomes(self, prev: Obs, cur: Obs) -> list[str]:
        out = []
        if cur.stagnant_turns > 0 and cur.stagnant_turns > prev.stagnant_turns:
            out.append("NO_CHANGE")
            if cur.stagnant_turns >= self.stuck_k:
                out.append("STUCK")
        elif cur.screen_seen is not None:
            out.append("SCREEN_NEW" if cur.screen_seen <= 1 else "SCREEN_REVISIT")
        ps, cs = prev.hud.get("score"), cur.hud.get("score")
        if ps is not None and cs is not None:
            if cs > ps: out.append("SCORE_UP")
            if cs < ps: out.append("SCORE_DOWN")
        pl, cl = prev.hud.get("lives"), cur.hud.get("lives")
        if pl is not None and cl is not None and cl < pl:
            out.append("LIFE_LOST")
        pf, cf = prev.hud.get("floor"), cur.hud.get("floor")
        if pf is not None and cf is not None and cf > pf:
            out.append("LEVEL_UP")
        if cur.menu:
            out.append("MENU")
        if self.run_len >= self.loop_k:
            out.append("LOOP")
        return out

    def step(self, cur: Obs) -> list[str]:
        """Record the effects of the previous action, then cur's own protocol events."""
        new = []
        if self.prev is None or self.prev.game != cur.game or self.prev.seed != cur.seed:
            self.prev, self.run_len = None, 0
            for s in ("GAME_START", "QUESTION"):
                self._emit(s, cur.turn); new.append(s)
        else:
            for s in self.outcomes(self.prev, cur):
                self._emit(s, self.prev.turn); new.append(s)
        self.run_len = self.run_len + 1 if self.prev and self.prev.chosen == cur.chosen else 1
        proto = ["CALL", "REPLY_OK", "PICK_TOP" if cur.picked_top else "PICK_SAMPLED"]
        macro_names = self.a.macros()
        proto.append("ACT_MACRO" if cur.chosen in macro_names else
                     ACT_KIND.get(cur.chosen.split(" ")[0], "ACT_MACRO"))
        proto.append("ACCEPTED" if cur.accepted else "REFUSED")
        for s in proto:
            self._emit(s, cur.turn); new.append(s)
        if cur.game_over:
            self._emit("GAME_OVER", cur.turn); new.append("GAME_OVER")
        self.prev = cur
        return new

    def end(self):
        if self.prev is not None:
            self._emit("GAME_END", self.prev.turn)


def enhance_all(obs: Iterable[Obs], alphabet: Alphabet) -> dict:
    traces, cur_key, enh = {}, None, None
    for o in obs:
        key = (o.seed, o.game)
        if key != cur_key:
            if enh: enh.end(); traces[cur_key] = enh.trace
            enh, cur_key = Enhancer(alphabet), key
        enh.step(o)
    if enh: enh.end(); traces[cur_key] = enh.trace
    return traces
