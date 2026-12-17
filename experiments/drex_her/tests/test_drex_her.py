import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from alphabet import Alphabet, Keyword, Monitor, SymbolDef, AlphabetEditRefused, BASE_SYMBOLS
from coach import Coach, PromptBook
from enhance import Enhancer, Obs


def base():
    a = Alphabet()
    for s in BASE_SYMBOLS:
        a.symbols[s] = SymbolDef(s, "base")
    for s in ["SCREEN_NEW", "SCREEN_REVISIT", "NO_CHANGE", "STUCK", "LOOP", "SCORE_UP", "GAME_OVER"]:
        a.symbols[s] = SymbolDef(s, "outcome", author="enhancer")
    a.keywords = [Keyword(["GAME_START"], "required", "start"), Keyword(["CALL_ERR"], "forbidden", "err")]
    return a


def test_monitor_and_guard():
    a = base(); m = Monitor(a)
    assert m.check(["GAME_START", "CALL"])["accepted"]
    assert not m.check(["GAME_START", "CALL_ERR"])["accepted"]
    with pytest.raises(AlphabetEditRefused):
        a.propose({"op": "retire_symbol", "name": "CALL_ERR"})
    a.propose({"op": "add_keyword", "symbols": ["STUCK", "STUCK"], "kind": "forbidden", "category": "stuck2"})
    m.rebuild(a)
    assert m.check(["GAME_START", "STUCK", "STUCK"])["forbidden"] == ["stuck2"]
    v = a.propose({"op": "add_symbol", "name": "MACRO_X", "kind": "macro", "definition": ["tap Space", "wait"]})
    assert v == a.version and "MACRO_X" in a.macros()


def test_enhancer_outcomes():
    a = base(); e = Enhancer(a, stuck_k=2)
    mk = lambda t, st, seen: Obs(0, "g", t, t * 0.8, "tap Space", "tap", True, True, False, seen, st)
    e.step(mk(0, 0, 1)); e.step(mk(1, 1, 1)); new = e.step(mk(2, 2, 1))
    assert "NO_CHANGE" in new and "STUCK" in new


def test_coach_escalates_and_resets():
    a = base(); c = Coach(a, PromptBook(), drought_turns=3, step_turns=2, game="g")
    syms = []
    for t in range(12):
        syms += c.observe(t, ["NO_CHANGE"], ["tap Space"] * (t + 1))
    assert {"COACH_TEMP", "COACH_PROMPT", "COACH_ALPHABET", "COACH_GOAL"} <= set(syms)
    assert c.k.temperature > 0.25 and c.level == 4
    assert "COACH_RESET" in c.observe(12, ["SCORE_UP"], [])
    assert c.p.strategy["QUESTION"] == c.baseline_question
