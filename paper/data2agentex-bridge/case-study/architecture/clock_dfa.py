"""A clock language for the entry: which symbols may occur at each (part of season, hour of day).
Fitted on recorded games, tested on games it was not fitted to (leave one out) and on the opponents' traces.
usage: python clock_dfa.py REPLAY_ROOT EPISODES_TXT OUT_JSON"""
import json, sys, glob, collections, statistics as st
ROOT, EPS, OUT = sys.argv[1:4]
PH = lambda d: 0 if d < 6 else 1 if d < 27 else 2
def symbols(a):
    a = a or {}; out = [("F", (a.get("farmer") or ["PASS"])[0])]
    out += [("H", (o or ["PASS"])[0]) for o in a.get("hands") or []]
    out += [("M", o[0] if o[0] in ("HIRE", "BUY_LAND") else o[0] + " " + str(o[1])) for o in a.get("market") or [] if o]
    return out
games = []
for line in open(EPS):
    if not line.strip(): continue
    ep, seat = line.split(); seat = int(seat)
    st_ = json.load(open((glob.glob(f"{ROOT}/replay{ep}/*.json") + glob.glob(f"{ROOT}/more/{ep}/*.json"))[0]))
    steps = st_["steps"]; rw = st_["rewards"]
    tr = {s: [(PH(t // 24), t % 24, symbols(steps[t + 1][s]["action"])) for t in range(len(steps) - 1)] for s in (0, 1)}
    games.append({"ep": ep, "own": tr[seat], "opp": tr[1 - seat], "won": rw[seat] > rw[1 - seat]})
def fit(traces):
    allowed = collections.defaultdict(set)
    for tr in traces:
        for p, h, syms in tr: allowed[(p, h)].update(syms)
    return allowed
def accepted(tr, allowed):
    ok = [all(s in allowed[(p, h)] for s in syms) for p, h, syms in tr]
    days = [all(ok[d * 24:(d + 1) * 24]) for d in range(len(ok) // 24)]
    return sum(ok), len(ok), sum(days), len(days)
loo = []
for i, g in enumerate(games):
    a = fit([x["own"] for j, x in enumerate(games) if j != i]); loo.append(accepted(g["own"], a))
A = fit([g["own"] for g in games]); opp = [accepted(g["opp"], A) for g in games]
size = sum(len(v) for v in A.values()); alpha = len(set().union(*A.values()))
print(f"clock language fitted on {len(games)} games: {len(A)} states (3 parts of season x 24 hours), alphabet {alpha} symbols, {size} permitted (state, symbol) pairs of {len(A) * alpha}")
t = sum(x[0] for x in loo); n = sum(x[1] for x in loo); d = sum(x[2] for x in loo); nd = sum(x[3] for x in loo)
print(f"own games, each tested on a language fitted to the other 14: turns accepted {t} of {n} ({100*t/n:.1f}%), days {d} of {nd}; per game min {min(100*x[0]/x[1] for x in loo):.1f}% max {max(100*x[0]/x[1] for x in loo):.1f}%")
t2 = sum(x[0] for x in opp); n2 = sum(x[1] for x in opp)
rates = sorted(100 * x[0] / x[1] for x in opp)
print(f"opponents in the same games: turns accepted {t2} of {n2} ({100*t2/n2:.1f}%); per opponent {[round(r) for r in rates]}; days accepted {sum(x[2] for x in opp)} of {sum(x[3] for x in opp)}")
print("opponent acceptance vs result (entry won?):", sorted((round(100 * o[0] / o[1]), g["won"]) for o, g in zip(opp, games)))
# strict hour and season rules that hold in all 15 games
hours = collections.defaultdict(set); parts = collections.defaultdict(set); cnt = collections.Counter()
for g in games:
    for p, h, syms in g["own"]:
        for s in syms: hours[s].add(h); parts[s].add(p); cnt[s] += 1
def span(hs):
    hs = sorted(hs); out = []; a = b = hs[0]
    for x in hs[1:]:
        if x == b + 1: b = x
        else: out.append((a, b)); a = b = x
    out.append((a, b)); return ",".join(f"{a}" if a == b else f"{a}-{b}" for a, b in out)
print("symbols with a restricted clock or calendar (count | hours seen | parts of season seen):")
for s, c in cnt.most_common():
    if len(hours[s]) < 23 or len(parts[s]) < 3: print(f"  {s[0]} {s[1]:22s} {c:6d} | {span(hours[s]):30s} | {''.join('OMC'[p] for p in sorted(parts[s]))}")
json.dump({"states": len(A), "alphabet": alpha, "pairs": size, "loo_turns": [t, n], "loo_days": [d, nd], "opp_turns": [t2, n2], "opp_rates": rates,
           "hours": {f"{k[0]} {k[1]}": sorted(v) for k, v in hours.items()}, "parts": {f"{k[0]} {k[1]}": sorted(v) for k, v in parts.items()}, "count": {f"{k[0]} {k[1]}": v for k, v in cnt.items()}}, open(OUT, "w"))
