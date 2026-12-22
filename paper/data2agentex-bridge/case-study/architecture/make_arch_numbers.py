"""Writes arch_numbers.tex (macros and the clock chart) for Section 6.
usage: python make_arch_numbers.py REPLAY_ROOT EPISODES_TXT LAYERS_SUMMARY_JSON CLOCK_DFA_JSON ABLATION_JSON OUT_TEX"""
import json, sys, glob, collections, statistics as st
ROOT, EPS, LAY, DFA, ABL, OUT = sys.argv[1:7]
PH = lambda d: 0 if d < 6 else 1 if d < 27 else 2
cnt = collections.defaultdict(lambda: [0] * 24); part = collections.defaultdict(lambda: [0] * 3)
firstwater = []; handdays = 0
for line in open(EPS):
    if not line.strip(): continue
    ep, seat = line.split(); seat = int(seat)
    steps = json.load(open((glob.glob(f"{ROOT}/replay{ep}/*.json") + glob.glob(f"{ROOT}/more/{ep}/*.json"))[0]))["steps"]
    seen = {}
    for t in range(len(steps) - 1):
        a = steps[t + 1][seat]["action"] or {}; h, d = t % 24, t // 24
        if h == 0: seen = {}
        def add(k): cnt[k][h] += 1; part[k][PH(d)] += 1
        add("F " + (a.get("farmer") or ["PASS"])[0])
        for i, o in enumerate(a.get("hands") or []):
            v = (o or ["PASS"])[0]; add("H " + v)
            if i not in seen: seen[i] = None; handdays += 1
            if v == "WATER" and seen[i] is None: seen[i] = h; firstwater.append(h)
        for o in a.get("market") or []:
            if not o: continue
            add("M " + o[0]); add("M " + o[0] + " " + str(o[1])) if o[0] not in ("HIRE", "BUY_LAND") else None
ROWS = [("M HIRE", "hire a hand"), ("H PICKUP", "hand: pick up"), ("H WATER", "hand: water"), ("H PLANT", "hand: plant"), ("H FEED", "hand: feed"),
        ("H HARVEST", "hand: harvest"), ("H FERTILIZE", "hand: fertilize"), ("H DIG", "hand: dig"), ("H DROP", "hand: drop"),
        ("F PICKUP", "farmer: pick up"), ("F WATER", "farmer: water"), ("F HARVEST", "farmer: harvest"), ("F DIG", "farmer: dig"),
        ("M BUY_LAND", "buy land"), ("M BUY_ANIMAL", "buy animals"), ("M BUY_SEED MELON", "buy melon seed"), ("M SELL MELON", "sell melons"),
        ("M SELL MILK", "sell milk"), ("M SELL CARROT", "sell carrots")]
L = []
for k, lab in ROWS:
    c = cnt[k]; m = max(c); bars = "".join("\\rule{3.3pt}{%.1fpt}\\hspace{0.5pt}" % (1.0 + 6.0 * x / m) if x else "\\hspace{3.8pt}" for x in c)
    marks = " & ".join("$\\bullet$" if x else "--" for x in part[k])
    L.append(f"{lab} & {bars} & {marks} \\\\")
S = json.load(open(LAY)); D = json.load(open(DFA))
fam = collections.OrderedDict([("Schedule repair", ["BASE"]), ("Sale timing", ["_ORDER", "_R36", "_R37", "_OR2", "_V44Y", "_E334", "_IG_", "_V7_BASE", "_V7_MPX", "_V7_CXD", "_V7_MG", "_V7_IG", "_V92_P", "_MZ", "_PG", "_CL"]),
       ("Crops and inputs", ["_V219", "_R51_INPUT", "_V9_CARROT", "_V9_FERT", "_CA", "_E402", "_E410", "_R127"]), ("Livestock", ["_R85", "_R95", "_R97", "_HD2", "_V231", "_V7_HR"]),
       ("Storage at day end", ["_PRE_ROOM", "_R51_WAREHOUSE", "_P_overflow", "_SR", "_V9_COURIER", "_CH"]), ("First and last day", ["_V9_OPENING", "_PRE_TERMINAL", "_SHOP_PARENT"])])
F = []; G = 15
for f, pre in fam.items():
    ls = [l for l in S if any(l.startswith(p) for p in pre) and (S[l]["u"] or S[l]["m"])]
    u = sum(S[l]["u"] for l in ls); m = sum(S[l]["m"] for l in ls); hh = collections.Counter(); dd = collections.Counter()
    for l in ls:
        for key in ("hu", "hm"):
            for k, v in S[l][key].items(): hh[int(k)] += v
        for key in ("du", "dm"):
            for k, v in S[l][key].items(): dd[int(k)] += v
    ev = 100 * sum(hh[h] for h in range(20, 24)) / (u + m); days = sorted(dd.elements()); lo, hi = days[len(days) // 20] + 1, days[-len(days) // 20 - 1] + 1
    F.append(f"{f} & {len(ls)} & {u / G:.0f} & {m / G:.0f} & {lo}--{hi} & {ev:.0f}\\% \\\\")
mac = {}
def M(k, v): mac[k] = v
fw = sorted(firstwater); M("arFirstWaterMed", st.median(fw)); M("arFirstWaterNoon", round(100 * sum(h < 12 for h in fw) / len(fw)))
M("arFirstWaterDays", f"{len(fw):,}".replace(",", "{,}")); M("arHandDays", f"{handdays:,}".replace(",", "{,}"))
c = cnt["M HIRE"]; M("arHireZero", round(100 * c[0] / sum(c))); c = cnt["H PICKUP"]; M("arPickupEarly", round(100 * sum(c[1:4]) / sum(c)))
c = cnt["H WATER"]; M("arWaterLast", round(100 * c[23] / sum(c))); M("arWaterN", f"{sum(c):,}".replace(",", "{,}"))
M("arStates", D["states"]); M("arAlphabet", D["alphabet"]); M("arPairs", f"{D['pairs']:,}".replace(",", "{,}")); M("arPairsAll", f"{D['states'] * D['alphabet']:,}".replace(",", "{,}"))
M("arLooPct", "%.1f" % (100 * D["loo_turns"][0] / D["loo_turns"][1])); M("arLooDays", D["loo_days"][0]); M("arLooDaysAll", D["loo_days"][1])
r = D["opp_rates"]; M("arOppLow", sum(x < 90 for x in r)); M("arOppLowLo", round(min(r))); M("arOppLowHi", round(max(x for x in r if x < 90))); M("arOppHigh", sum(x >= 90 for x in r)); M("arOppHighLo", round(min(x for x in r if x >= 90)))
act = [l for l in S if S[l]["u"] or S[l]["m"]]; M("arLayersActive", len(act)); M("arLayersUnit", sum(1 for l in act if S[l]["u"])); M("arLayersMarketOnly", sum(1 for l in act if not S[l]["u"]))
try:
    A = json.load(open(ABL)); names = {"tape": "Tape", "BASE@937": "Repair", "_R127_PARENT@5985": "Mid", "core_fixed": "Fixed", "core_no:hand_align": "NoAlign", "core_no:weed_repair": "NoWeed", "core_no:sell_lead": "NoLead",
        "_R97_PARENT@2904": "Quarter", "_P_overflow_338343@4216": "Half", "_LEDGER_PARENT@6905": "Late"}
    for v, nm in names.items():
        g = [x for x in A if x["variant"] == v and x["status"] == ["DONE", "DONE"]]
        if not g: continue
        d = [x["me"] - x["opp"] for x in g]; M(f"ab{nm}W", sum(x > 0 for x in d)); M(f"ab{nm}L", sum(x < 0 for x in d)); M(f"ab{nm}D", sum(x == 0 for x in d)); M(f"ab{nm}N", len(g))
        md = st.median(d); M(f"ab{nm}Margin", ("$+$" if md > 0 else "$-$" if md < 0 else "") + f"{abs(md):,.0f}".replace(",", "{,}")); M(f"ab{nm}Cash", f"{st.median(x['me'] for x in g):,.0f}".replace(",", "{,}"))
        if v == "core_fixed":
            o = [x["me"] - x["opp"] for x in g if x["info"].get("table_route") != 105]; sm = [x["me"] - x["opp"] for x in g if x["info"].get("table_route") == 105]
            M("abFixedOther", len(o)); M("abFixedOtherW", sum(x > 0 for x in o)); M("abFixedOtherL", sum(x < 0 for x in o)); M("abFixedSame", len(sm)); M("abFixedSameD", sum(abs(x) < 1e-9 for x in sm))
except FileNotFoundError: pass
with open(OUT, "w") as f:
    f.write("% Generated by make_arch_numbers.py. Do not edit.\n")
    for k, v in mac.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
    f.write("\\newcommand{\\arClockRows}{%\n" + "\n".join(L) + "}\n\\newcommand{\\arFamilyRows}{%\n" + "\n".join(F) + "}\n")
print(open(OUT).read()[:6000])
