import json, sys, glob, collections
S = "/private/tmp/claude-503/s/877539897225/scratchpad"
MAIN = S + "/pkg56568083/main.py"
env = {}; exec(compile(open(MAIN, encoding="utf-8").read(), MAIN, "exec"), env)
R = env["_ROUTES"]; RO = json.load(open(S + "/arch/routes.json")) if False else None
PH = lambda d: 0 if d < 6 else 1 if d < 27 else 2
def symbols(a):
    a = a or {}; out = [("F", (a.get("farmer") or ["PASS"])[0])]
    out += [("H", (o or ["PASS"])[0]) for o in a.get("hands") or []]
    out += [("M", o[0] if o[0] in ("HIRE", "BUY_LAND") else o[0] + " " + str(o[1])) for o in a.get("market") or [] if o]
    return out
# language of the schedules as the macrocontroller can play them: opening of 0, any schedule mid-season, closing of 2
A = collections.defaultdict(set)
for rid, tape in R.items():
    for t, a in enumerate(tape):
        ok = (t < 144 and rid == 0) or (144 <= t < 648) or (t >= 648 and rid == 2)
        if ok: A[(PH(t // 24), t % 24)].update(symbols(a))
tot = acc = 0; symtot = symacc = 0; out = collections.Counter(); outU = outM = 0
for line in open(S + "/repro3/episodes.txt"):
    if not line.strip(): continue
    ep, seat = line.split(); seat = int(seat)
    steps = json.load(open((glob.glob(f"{S}/replay{ep}/*.json") + glob.glob(f"{S}/more/{ep}/*.json"))[0]))["steps"]
    for t in range(len(steps) - 1):
        syms = symbols(steps[t + 1][seat]["action"]); k = (PH(t // 24), t % 24)
        bad = [s for s in syms if s not in A[k]]; tot += 1; acc += not bad; symtot += len(syms); symacc += len(syms) - len(bad)
        for s in bad: out[s] += 1; outU += s[0] != "M"; outM += s[0] == "M"
print(f"schedule clock language: {sum(len(v) for v in A.values())} permitted pairs")
print(f"recorded play inside the schedules' clock language: turns {acc} of {tot} ({100*acc/tot:.1f}%), symbols {symacc} of {symtot} ({100*symacc/symtot:.2f}%)")
print(f"symbols outside: unit {outU}, market {outM}; top:", out.most_common(12))
# hand day: first hour at which each op appears in schedules
first = collections.defaultdict(lambda: 99); last = collections.defaultdict(lambda: -1)
for rid, tape in R.items():
    for t, a in enumerate(tape):
        for u, o in symbols(a):
            if u != "F": first[(u, o)] = min(first[(u, o)], t % 24); last[(u, o)] = max(last[(u, o)], t % 24)
print("schedules: earliest/latest hour:", {f"{k[0]} {k[1]}": (first[k], last[k]) for k in sorted(first) if first[k] > 0 or last[k] < 23})
