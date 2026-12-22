import json, collections, sys
R = json.load(open(sys.argv[1])); order = max((r["order"] for r in R), key=len)
if "TAPE@0" not in order: order = order
agg = collections.defaultdict(lambda: {"u": 0, "m": 0, "hu": collections.Counter(), "hm": collections.Counter(), "du": collections.Counter(), "dm": collections.Counter(), "tr": collections.Counter(), "add": collections.Counter(), "dele": collections.Counter(), "grow": 0, "games": set()})
turns = sum(r["turns"] for r in R)
for gi, r in enumerate(R):
    for x in r["rows"]:
        a = agg[x["layer"]]; h, d = x["step"] % 24, x["step"] // 24; a["games"].add(gi)
        if x["farmer"] or x["hands"]:
            a["u"] += 1; a["hu"][h] += 1; a["du"][d] += 1
            for o, n in x["units"]: a["tr"][f"{o}>{n}"] += 1
            a["grow"] += x["grow"] != 0
        if x["market"]:
            a["m"] += 1; a["hm"][h] += 1; a["dm"][d] += 1
            for k, v in x["madd"].items(): a["add"][k] += v
            for k, v in x["mdel"].items(): a["dele"][k] += v
rng = lambda c: (f"{min(c)}-{max(c)}" if c else "")
top = lambda c, n=3: " ".join(f"{k}:{v}" for k, v in c.most_common(n))
print(f"{len(R)} games, {turns} turns; routes used: {sorted({x for r in R for x in r.get('routes', [])})}")
print(f"{'layer':32s} {'unit':>5s} {'mkt':>5s} {'gms':>3s} | unit hours   days  | mkt hours   days | what changes")
names = ["BASE@937"] + [l for l in order if l != "BASE@937"]
for l in names:
    a = agg.get(l)
    if not a or not (a["u"] or a["m"]): continue
    print(f"{l:32s} {a['u']:5d} {a['m']:5d} {len(a['games']):3d} | {rng(a['hu']):>6s} {rng(a['du']):>6s} | {rng(a['hm']):>6s} {rng(a['dm']):>6s} | {top(a['tr'])} || +{top(a['add'], 2)} -{top(a['dele'], 2)}")
silent = [l for l in names if not (agg.get(l) and (agg[l]['u'] or agg[l]['m']))]
print("layers that changed nothing in these games:", len(silent), "of", len(names))
json.dump({l: {"u": a["u"], "m": a["m"], "hu": a["hu"], "hm": a["hm"], "du": a["du"], "dm": a["dm"], "tr": a["tr"].most_common(8), "add": a["add"], "dele": a["dele"], "games": len(a["games"])} for l, a in agg.items()}, open("layers_summary.json", "w"))
