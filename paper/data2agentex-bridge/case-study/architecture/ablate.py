"""What each level of the entry adds: seeded games of truncated versions of the submitted file against the complete public agent.
The file is loaded as the competition loads it. usage: python ablate.py OUT_JSON N_SEEDS VARIANT..."""
import os, sys, json, copy, statistics as st, multiprocessing as mp
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CORE = "_V7_HR_PARENT@7391"; FIXED = 105

def build(variant):
    import trace_layers as T
    env = {}; exec(compile(T.SRC, T.MAIN, "exec"), env)
    fns = {T.label(v): v for v in env.values() if T.agent_shaped(v)}
    top = [v for v in env.values() if callable(v)][-1]
    info = {}
    if variant == "entry": return top, info
    if variant == "core": return fns[CORE], info
    if variant == "tape":                                   # the routed schedule alone
        router, R, state = env["_router"], env["_ROUTES"], {}
        def agent(obs, cfg=None):
            step = int(obs["step"]); s = state.setdefault(int(obs["player"]), {})
            tape = R[router(obs, step, s)]; info["route"] = s.get("route", 0) if step < 648 else info.get("route")
            return copy.deepcopy(tape[step]) if step < len(tape) else {"farmer": ["PASS"], "hands": [], "market": []}
        return agent, info
    if variant == "core_fixed":                             # complete public agent, one mid-season schedule for every game
        ch = env["_IMPL"].chassis; orig = ch.router
        def router(obs, step, state):
            r = orig(obs, step, state)
            if state.get("day6") and not state.get("day27"):
                info.setdefault("table_route", state["route"]) if state["route"] != FIXED or "table_route" in info else info.setdefault("table_route", FIXED)
                state["route"] = FIXED
            return state.get("route", 0)
        ch.router = router
        return fns[CORE], info
    if variant.startswith("core_no:"):                      # complete public agent with one chassis repair switched off
        cfg = env["_IMPL"].chassis.cfg; key = variant.split(":", 1)[1]
        if isinstance(cfg, dict): assert cfg.get(key) is True, (key, cfg); cfg[key] = False
        else: assert getattr(cfg, key) is True, key; setattr(cfg, key, False)
        return fns[CORE], info
    return fns[variant], info                               # the stack up to and including this function

def play(job):
    import logging; logging.disable(logging.CRITICAL)
    from kaggle_environments import make
    variant, seed, seat = job
    try: a, info = build(variant); b, _ = build("core")
    except Exception as e: return {"variant": variant, "seed": seed, "seat": seat, "me": 0, "opp": 0, "status": ["BUILD_ERROR", repr(e)[:200]], "info": {}}
    env = make("kaggriculture", configuration={"seed": seed}, debug=False)
    env.run([a, b] if seat == 0 else [b, a]); last = env.steps[-1]
    return {"variant": variant, "seed": seed, "seat": seat, "me": last[seat]["reward"], "opp": last[1 - seat]["reward"],
            "status": [last[0]["status"], last[1]["status"]], "info": info}

if __name__ == "__main__":
    out, n, variants = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    jobs = [(v, s, k) for s in range(90000, 90000 + n) for k in (0, 1) for v in variants]
    res = []
    with mp.get_context("spawn").Pool(10, maxtasksperchild=6) as pool:
        for x in pool.imap(play, jobs, chunksize=1):
            res.append(x)
            if len(res) % len(variants) == 0: json.dump(res, open(out, "w")); print("done", len(res), flush=True)
    json.dump(res, open(out, "w"))
    for v in variants:
        r = [x for x in res if x["variant"] == v]; m = [x["me"] - x["opp"] for x in r]
        print(f"{v:28s} W {sum(d > 0 for d in m):3d} L {sum(d < 0 for d in m):3d} D {sum(d == 0 for d in m):3d} | median cash {st.median(x['me'] for x in r):9,.0f} | median margin {st.median(m):+10,.0f} | bad status {sum(x['status'] != ['DONE', 'DONE'] for x in r)}", flush=True)
