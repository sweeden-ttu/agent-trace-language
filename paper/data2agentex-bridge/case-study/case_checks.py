import json, sys, os, collections
from kaggle_environments.agent import get_last_callable
HERE = os.getcwd()
ENTRY = os.path.join(HERE, "pkg56568083", "main.py"); BASE = os.path.join(HERE, "fam", "56555905", "x", "main.py")
norm = lambda a: (a.get("farmer"), a.get("hands") or [], a.get("market") or [])

def monitor(events):
    """DFA over {consult, sale, end}: a sale is allowed only after a consult in the same turn."""
    q, first_bad, bad = "q0", None, 0
    for turn, e in events:
        if e == "end": q = "q0"; continue
        if e == "consult": q = "q1"
        elif q == "q0":                      # sale with no consult: DFA goes to the dead state
            bad += 1
            if first_bad is None: first_bad = turn
    return {"accepted": bad == 0, "first_rejected_turn": first_bad, "unconsulted_sales": bad}

def load(kind):
    if kind == "loader":
        fn = get_last_callable(open(ENTRY).read(), path=ENTRY); return fn, fn.__globals__
    if kind == "base":
        fn = get_last_callable(open(BASE).read(), path=BASE); return fn, fn.__globals__
    ns = {"__file__": ENTRY, "__name__": "v"}; sys.path.insert(0, os.path.dirname(ENTRY))
    exec(compile(open(ENTRY).read(), ENTRY, "exec"), ns); return ns["agent"], ns

DRAWS = range(5)

def run(kind, rep, seat, draw=0):
    fn, g = load(kind); cfg = rep["configuration"]; steps = rep["steps"]; acts, events, calls = [], [], [0]
    pl = g.get("_MZ_PLANNER")
    if pl is not None:
        # The search adds Gumbel noise and stops on a 45 ms clock. Fix the noise and drop the clock,
        # so that a run can be repeated; the draws show how much the noise alone moves the result.
        import torch
        torch.set_num_threads(1); torch.manual_seed(draw); pl.mcts.time_budget_ms = None
        for name in ("search", "evaluate_expansion"):
            def wrap(f):
                def w(*a, **k):
                    calls[0] += 1; events.append((turn[0], "consult")); return f(*a, **k)
                return w
            setattr(pl, name, wrap(getattr(pl, name)))
    turn = [0]
    for t in range(1, len(steps)):
        turn[0] = t - 1
        obs = dict(steps[t-1][0]["observation"]); obs.update(steps[t-1][seat]["observation"])
        before = g.get("_MZ_REPORT", {}).get("trickle_sells", 0)
        a = fn(json.loads(json.dumps(obs)), cfg); acts.append(norm(a))
        events += [(t - 1, "sale")] * (g.get("_MZ_REPORT", {}).get("trickle_sells", 0) - before)
        events.append((t - 1, "end"))
    return acts, events, calls[0], pl is not None

rows = []
for spec in sys.argv[2:]:
    path, seat = spec.rsplit(":", 1); seat = int(seat); rep = json.load(open(path))
    rec = [norm(rep["steps"][t][seat]["action"]) for t in range(1, len(rep["steps"]))]
    A, evA, cA, plA = run("loader", rep, seat); B, _, _, _ = run("base", rep, seat); C, evC, cC, plC = run("net", rep, seat)
    more = [run("net", rep, seat, d) for d in DRAWS[1:]]
    net_by_draw = [sum(c != r for c, r in zip(X[0], rec)) for X in [(C,)] + more]
    calls_by_draw = [cC] + [X[2] for X in more]
    dfa_by_draw = [monitor(evC)["accepted"]] + [monitor(X[1])["accepted"] for X in more]
    units = [1 + len(r[1]) for r in rec]
    rows.append({"episode": rep["info"]["EpisodeId"], "seat": seat, "turns": len(rec),
        "loader_match": sum(a == r for a, r in zip(A, rec)), "loader_planner": plA, "loader_consults": cA,
        "loader_dfa": monitor(evA), "loader_sales": sum(e == "sale" for _, e in evA),
        "unit_ops": sum(units), "max_units": max(units), "orders": sum(len(r[2]) for r in rec),
        "base_differs": sum(b != r for b, r in zip(B, rec)),
        "base_unit_op_differs": sum((b[0], b[1]) != (r[0], r[1]) for b, r in zip(B, rec)),
        "net_differs_by_draw": net_by_draw, "net_consults_by_draw": calls_by_draw, "net_dfa_by_draw": dfa_by_draw,
        "net_planner": plC, "net_consults": cC, "net_differs": sum(c != r for c, r in zip(C, rec)), "net_dfa": monitor(evC),
        "reward": rep["rewards"][seat], "opp_reward": rep["rewards"][1-seat]})
    r = rows[-1]
    print(f"{r['episode']} seat {seat}: loader match {r['loader_match']}/{r['turns']} consults {r['loader_consults']} sales {r['loader_sales']} unconsulted {r['loader_dfa']['unconsulted_sales']} | base differs {r['base_differs']} (unit ops {r['base_unit_op_differs']}) | net: consults {r['net_consults']} differs {r['net_differs']} dfa {'accept' if r['net_dfa']['accepted'] else 'reject'} | {'won' if r['reward']>r['opp_reward'] else 'lost'}", flush=True)
json.dump(rows, open(sys.argv[1], "w"), indent=1)
S = lambda k: sum(r[k] for r in rows)
print(f"TOTAL games {len(rows)}: loader match {S('loader_match')}/{S('turns')} | loader consults {S('loader_consults')} | sales {S('loader_sales')} (unconsulted {sum(r['loader_dfa']['unconsulted_sales'] for r in rows)}) | DFA rejects loader trace in {sum(not r['loader_dfa']['accepted'] for r in rows)} games, accepts networked trace in {sum(r['net_dfa']['accepted'] for r in rows)} | base differs on {S('base_differs')} turns, unit ops on {S('base_unit_op_differs')} | networked consults {S('net_consults')}, differs on {S('net_differs')} turns | unit ops {S('unit_ops')}, max units {max(r['max_units'] for r in rows)}, orders {S('orders')}")
