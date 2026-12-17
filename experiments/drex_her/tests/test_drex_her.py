"""Tests on live play only. Every trace and observation here comes from the GGA-DM-E05 Kaggle run v2 (two seeds x
four public games, recorded by the notebook's LoggedModel and events_of): fixtures/v2_drex_calls.jsonl (call and
decision records, probability vectors removed for size), v2_drex_event_trace.csv, v2_drex_monitor.json and
v2_drex_monitor_decisions.jsonl. No event sequence is written by hand."""
import collections, csv, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from alphabet import Alphabet, Monitor, AlphabetEditRefused
from coach import Coach, PromptBook
import enhance

FIX = os.path.join(os.path.dirname(__file__), "fixtures")
MONITOR_JSON = os.path.join(FIX, "v2_drex_monitor.json")


def live_traces():
    """{(seed, game): [symbol, ...]} as events_of emitted them on Kaggle."""
    out = collections.defaultdict(list)
    with open(os.path.join(FIX, "v2_drex_event_trace.csv")) as f:
        for r in csv.DictReader(f):
            out[(int(r["seed"]), r["game"])].append((int(r["position"]), r["symbol"]))
    return {k: [s for _, s in sorted(v)] for k, v in out.items()}


def live_obs():
    by = collections.defaultdict(list)
    for o in enhance.obs_from_calls_jsonl(os.path.join(FIX, "v2_drex_calls.jsonl")):
        by[(o.seed, o.game)].append(o)
    return by


def contains(seq, pat):
    return any(seq[i:i + len(pat)] == pat for i in range(len(seq) - len(pat) + 1))


def test_monitor_reproduces_kaggle_verdicts():
    recorded = {(d["seed"], d["game"]): d for d in map(json.loads, open(os.path.join(FIX, "v2_drex_monitor_decisions.jsonl")))}
    traces = live_traces()
    assert set(traces) == set(recorded) and len(traces) == 8
    m = Monitor(Alphabet.from_monitor_json(MONITOR_JSON))
    for key, trace in traces.items():
        v = m.check(trace)
        assert v["accepted"] == recorded[key]["accepted"], key
        assert v["missing"] == sorted(recorded[key]["missing"]), key


def test_monitor_agrees_with_keyword_search_on_live_traces():
    a = Alphabet.from_monitor_json(MONITOR_JSON)
    m = Monitor(a)
    for trace in live_traces().values():
        v = m.check(trace)
        want_forbidden = sorted({k.category for k in a.keywords if k.kind == "forbidden" and contains(trace, k.symbols)})
        want_missing = sorted({k.category for k in a.keywords if k.kind == "required"}
                              - {k.category for k in a.keywords if k.kind == "required" and contains(trace, k.symbols)})
        assert v["forbidden"] == want_forbidden and v["missing"] == want_missing


def test_trainer_edits_are_guarded_and_apply_to_live_traces():
    a = Alphabet.from_monitor_json(MONITOR_JSON)
    with pytest.raises(AlphabetEditRefused):
        a.propose({"op": "retire_symbol", "name": "CALL_ERR"})      # base symbols cannot be removed
    a.propose({"op": "add_keyword", "symbols": ["NO_CHANGE", "STUCK"], "kind": "forbidden", "category": "stuck"})
    m = Monitor(a)
    enhanced = {k: [s for s, _, _ in enhance.enhance_all(v, a)[k]] for k, v in live_obs().items()}
    flagged = 0
    for key, trace in enhanced.items():
        hit = "stuck" in m.check(trace)["forbidden"]
        assert hit == contains(trace, ["NO_CHANGE", "STUCK"]), key
        flagged += hit
    assert flagged >= 1            # blarglike and cavebots got stuck in the live run


def test_enhancer_outcomes_follow_live_observations():
    a = Alphabet.from_monitor_json(MONITOR_JSON)
    stuck_turns = 0
    for key, obs in live_obs().items():
        by_turn = {o.turn: o for o in obs}
        nxt = {obs[i].turn: obs[i + 1] for i in range(len(obs) - 1)}
        for sym, turn, _ in enhance.enhance_all(obs, a)[key]:
            if sym in ("NO_CHANGE", "STUCK"):
                assert nxt[turn].stagnant_turns > by_turn[turn].stagnant_turns
            if sym == "STUCK":
                assert nxt[turn].stagnant_turns >= 3
                stuck_turns += 1
            if sym == "SCREEN_NEW":
                assert nxt[turn].screen_seen <= 1
    assert stuck_turns > 0


def test_coach_escalates_on_live_droughts():
    """The v2 run never scored (no score was read then), so every live game is a drought: the coach must climb the
    ladder and raise temperature on each, and its acts must follow the order of the ladder."""
    a_base = Alphabet.from_monitor_json(MONITOR_JSON)
    for key, obs in live_obs().items():
        a = Alphabet.from_monitor_json(MONITOR_JSON)
        c = Coach(a, PromptBook(), game=key[1])
        trace = enhance.enhance_all(obs, a_base)[key]
        outs = collections.defaultdict(list)
        for s, t, _ in trace:
            outs[t].append(s)
        acts, syms = [], []
        for o in obs:
            acts.append(o.chosen)
            syms += c.observe(o.turn, sorted(outs[o.turn]), acts)
        assert "COACH_TEMP" in syms and c.k.temperature > c.k0.temperature, key
        order = [s for s in ("COACH_TEMP", "COACH_PROMPT", "COACH_GOAL") if s in syms]
        assert [syms.index(s) for s in order] == sorted(syms.index(s) for s in order), key
        assert "COACH_RESET" not in syms, key      # no SCORE_UP in the live run, so nothing to reset on
