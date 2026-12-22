"""Which layer of the entry changes the joint action, and when. The submitted file is loaded as the competition loads it
(exec in an empty namespace) and re-executed on recorded observations; every agent-shaped function is wrapped so that
its return value is recorded. usage: python trace_layers.py OUT_JSON SPEC... (SPEC = replay.json:seat)"""
import os, sys, json, re, types, inspect, collections, multiprocessing as mp
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
S = "/private/tmp/claude-503/s/877539897225/scratchpad"; MAIN = os.environ.get("ENTRY", S + "/pkg56568083/main.py")
SRC = open(MAIN, encoding="utf-8").read(); LINES = SRC.split("\n")
CAPT = [(i + 1, m.group(1)) for i, l in enumerate(LINES) for m in [re.match(r"^(_[A-Za-z0-9_]+?)\s*=\s*(agent|[A-Za-z_0-9]*agent[A-Za-z_0-9]*|_shadow_terminal|final_price_guard|\[v for v in list\(globals)", l)] if m]

def label(fn):
    """Name a layer function by the last capture statement above its definition."""
    line = fn.__code__.co_firstlineno; best = "BASE"
    for ln, name in CAPT:
        if ln < line: best = name
    return f"{best}@{line}"

def agent_shaped(v):
    if not isinstance(v, types.FunctionType): return False
    try: ps = list(inspect.signature(v).parameters)
    except Exception: return False
    return len(ps) == 2 and ps[0] in ("observation", "obs") and ps[1] in ("configuration", "config", "cfg")

snap = lambda a: json.loads(json.dumps(a))
norm = lambda a: (a.get("farmer"), a.get("hands") or [], a.get("market") or [])

def run(spec):
    path, seat = spec.rsplit(":", 1); seat = int(seat); rep = json.load(open(path)); st = rep["steps"]
    env = {}; exec(compile(SRC, MAIN, "exec"), env)
    top = [k for k, v in env.items() if callable(v)][-1]
    LOG = []; REAL = [None]; tracers = {}
    def make(fn):
        lab = label(fn)
        def traced(observation, configuration=None):
            out = fn(observation, configuration)
            if isinstance(out, dict) and "farmer" in out: LOG.append((lab, observation is REAL[0], snap(out)))
            return out
        traced.__dict__.update(fn.__dict__); traced.__wrapped__ = fn
        return traced
    for k, v in list(env.items()):
        if agent_shaped(v):
            if id(v) not in tracers: tracers[id(v)] = make(v)
            env[k] = tracers[id(v)]
    order = []; rows = []; same = 0; routes = set(); chain_sizes = collections.Counter(); offpath = 0
    for t in range(1, len(st)):
        obs = dict(st[t-1][0]["observation"]); obs.update(st[t-1][seat]["observation"]); obs = snap(obs)
        REAL[0] = obs; LOG.clear()
        out = env[top](obs, rep["configuration"]); same += norm(out) == norm(st[t][seat]["action"])
        main = [(l, o) for l, real, o in LOG if real]; offpath += len(LOG) - len(main)
        seen = {}                                            # last return of each function on the real observation
        for l, o in main: seen[l] = o
        chain = [(l, seen[l]) for l in dict.fromkeys(l for l, _ in main)]
        chain_sizes[len(chain)] += 1
        for l, _ in chain:
            if l not in order: order.append(l)
        step = t - 1
        try:
            ch = env["_IMPL"].chassis; route = ch.players[seat]["route"]; tape = env["_ROUTES"][route][step]
            chain = [("TAPE@0", snap(tape))] + chain; routes.add(route)
        except Exception: pass
        for (la, a), (lb, b) in zip(chain, chain[1:]):
            fa, ha, ma = norm(a); fb, hb, mb = norm(b)
            if (fa, ha) != (fb, hb) or ma != mb:
                units = [(x[0] if x else "PASS", y[0] if y else "PASS") for x, y in zip([fa] + ha, [fb] + hb) if x != y]
                grow = len(hb) - len(ha)
                va = collections.Counter(o[0] for o in ma if o); vb = collections.Counter(o[0] for o in mb if o)
                rows.append({"layer": lb, "step": step, "farmer": fa != fb, "hands": ha != hb, "market": ma != mb, "units": units[:16], "grow": grow,
                             "madd": dict(vb - va), "mdel": dict(va - vb)})
    return {"spec": spec, "same": same, "turns": len(st) - 1, "order": order, "rows": rows, "chain_sizes": dict(chain_sizes), "offpath": offpath, "top": top, "routes": sorted(routes)}

if __name__ == "__main__":
    out, specs = sys.argv[1], sys.argv[2:]
    with mp.get_context("spawn").Pool(min(8, len(specs)), maxtasksperchild=1) as pool: res = pool.map(run, specs)
    json.dump(res, open(out, "w"))
    for r in res: print(r["spec"].split("/")[-1][:34], "reproduced", r["same"], "of", r["turns"], "| layers on the main path:", len(r["order"]), "| chain sizes", r["chain_sizes"], "| calls on other observations", r["offpath"], "| edits", len(r["rows"]))
