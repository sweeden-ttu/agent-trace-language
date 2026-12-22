"""Levels of the entry (route, wrappers, hand schedules) and a learned Type-3 language, over recorded games.

usage: python levels.py ENTRY_MAIN_PY REPLAY_DIR EPISODES_TXT LANGUAGE_JSON OUT_JSON
ENTRY_MAIN_PY is parsed as text and never executed. EPISODES_TXT holds "episode seat" lines.
"""
import ast, base64, json, re, sys, zlib
from multiprocessing import Pool
MAIN, DIR, EPS, LANG, OUT = sys.argv[1:6]
A, B, END = 144, 648, 719                      # the router's two fixed switch turns, last acting turn + 1


def load_routes():
    src = open(MAIN, encoding="utf-8").read()
    lit = lambda n: ast.literal_eval(re.search(rf"^{n}\s*=\s*(\{{.*\}})\s*$", src, re.M).group(1))
    d = json.loads(zlib.decompress(base64.b85decode(re.search(r"_R108_DATA=json\.loads\(zlib\.decompress\(base64\.b85decode\('([^']*)'", src).group(1))))
    return ({int(k): [d["actions"][i] for i in v] for k, v in d["routes"].items()},
            {tuple(r["shops"]): r["route"] for r in d["shops"]}, lit("_R110_OLD_SHOPS"), lit("_V92_TABLE"))


def grams(s, k):
    p = "^" * (k - 1) + s + "$"
    return {p[i:i + k] for i in range(len(p) - k + 1)}


def fib_cost(k0, k1):
    a, b, out = 1, 1, 0
    for i in range(k1):
        out += a if i >= k0 else 0
        a, b = b, a + b
    return out


def game(job):
    ep, seat = job
    tape, new, old, v92 = load_routes()
    L = json.load(open(LANG)); code = L["code"]
    lang = {k: set().union(*(grams(d, k) for d in L["fit_days"])) for k in (2, 3)}
    rep = json.load(open(f"{DIR}/episode-{ep}-replay.json")); st = rep["steps"]
    shops = tuple(st[A][0]["observation"]["town"]["unlocked_shops"][:2])
    route = old.get(shops, 0) if "YARN_STORE" in shops else new.get(shops, 100)
    route = v92.get(shops, route)
    r = {"episode": ep, "in_fit": rep["id"] in L["fit_ids"], "shops": shops, "route": route, "route_in_main_table": route in tape,
         "won": rep["rewards"][seat] > rep["rewards"][1 - seat], "turns": 0, "unit_same": 0, "market_same": 0,
         "hand_orders": 0, "hand_same": 0}
    days, kinds = {}, set()
    for t in range(END):
        rt = 0 if t < A else route if t < B else 2
        if rt not in tape: continue
        p, q = tape[rt][t], st[t + 1][seat]["action"]
        ph, qh = p.get("hands") or [], q.get("hands") or []
        r["turns"] += 1
        r["unit_same"] += p["farmer"] == q["farmer"] and ph == qh
        r["market_same"] += (p.get("market") or []) == (q.get("market") or [])
        for i, o in enumerate(qh):
            ok = i < len(ph) and ph[i] == o
            r["hand_orders"] += 1; r["hand_same"] += ok
            days.setdefault((t // 24, i), []).append((json.dumps(o), ok))
    r["hand_days"] = len(days)
    r["hand_days_exact"] = sum(all(ok for _, ok in v) for v in days.values())
    r["schedules_distinct"] = len({(d, tuple(o for o, _ in v)) for (d, _), v in days.items()})  # within one day
    for name, s in (("own", seat), ("opp", 1 - seat)):
        toks, hires, cost, most = [[] for _ in range(30)], 0, 0, 0
        for t in range(1, len(st)):
            for o in (st[t][s]["action"] or {}).get("market") or []:
                toks[t // 24].append(code.get(":".join(str(x) for x in o[:2] if isinstance(x, str)), "?"))
            a, b = st[t - 1][0]["observation"], st[t][0]["observation"]
            k0, k1 = a["farms"][s]["hires_today"], b["farms"][s]["hires_today"]
            if a["day"] == b["day"] and k1 > k0: hires += k1 - k0; cost += fib_cost(k0, k1); most = max(most, k1)
        r[name] = {"hires": hires, "hire_cost": cost, "most_hired_in_a_day": most, "score": rep["rewards"][s],
                   "days_rejected": {k: sum(not grams("".join(d), k) <= lang[k] for d in toks) for k in lang}}
    return r


if __name__ == "__main__":
    jobs = [(int(a), int(b)) for a, b in (l.split() for l in open(EPS) if l.strip())]
    with Pool(4) as p: rows = p.map(game, jobs, chunksize=1)
    json.dump(rows, open(OUT, "w"), indent=1)
    S = lambda k: sum(r[k] for r in rows)
    for r in rows: print(r["episode"], r["shops"], r["route"], r["route_in_main_table"], "won" if r["won"] else "lost", r["unit_same"], r["market_same"], r["turns"], r["hand_days"], r["schedules_distinct"], r["own"], r["opp"], r["in_fit"])
    print({k: S(k) for k in ("turns", "unit_same", "market_same", "hand_orders", "hand_same", "hand_days", "hand_days_exact", "schedules_distinct", "in_fit")}, "routes", len({r["route"] for r in rows}))
    for k in (2, 3):
        w = sum(r["own" if r["won"] else "opp"]["days_rejected"][k] for r in rows); l = sum(r["opp" if r["won"] else "own"]["days_rejected"][k] for r in rows)
        print("k", k, "rejected days: winners", w, "losers", l, "of", 30 * len(rows), "| entry", sum(r["own"]["days_rejected"][k] for r in rows), "opponents", sum(r["opp"]["days_rejected"][k] for r in rows))
