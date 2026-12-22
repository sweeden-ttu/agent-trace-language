import os, sys, json, statistics as st
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
import multiprocessing as mp
HERE = os.getcwd()
ENTRY = os.path.join(HERE, "pkg56568083", "main.py")
BASE = os.path.join(HERE, "fam", "56555905", "x", "main.py")
REPLAY = os.path.join(HERE, "replay113579891", "episode-113579891-replay.json")

DRAWS = range(5)

def load(kind, noise=0):
    from kaggle_environments.agent import get_last_callable
    if kind in ("entry", "base"):          # exactly as the competition loader does it
        p = ENTRY if kind == "entry" else BASE
        return get_last_callable(open(p).read(), path=p)
    ns = {"__file__": ENTRY, "__name__": "v"}   # "net": __file__ defined, so the network loads
    sys.path.insert(0, os.path.dirname(ENTRY))
    exec(compile(open(ENTRY).read(), ENTRY, "exec"), ns)
    assert ns["_MZ_PLANNER"] is not None
    import torch                                   # fixed search noise, no 45 ms clock: repeatable
    torch.manual_seed(noise); ns["_MZ_PLANNER"].mcts.time_budget_ms = None
    return ns["agent"]

def play(job):
    import logging; logging.disable(logging.CRITICAL)
    import torch; torch.set_num_threads(1)
    from kaggle_environments import make
    kind, seed, seat, draw = job
    noise = 1000 * draw + 2 * (seed % 1000) + (0 if seat == "replay" else seat)
    env = make("kaggriculture", configuration={"seed": seed}, debug=False)
    if seat == "replay":
        rep = json.load(open(REPLAY))
        acts = [[rep["steps"][t][i]["action"] for t in range(1, 720)] for i in (0, 1)]
        def fixed(i):
            def f(obs, conf=None): return acts[i][obs["step"]]
            return f
        me = fixed(0) if kind == "recorded" else load(kind, noise)
        env.run([me, fixed(1)]); mine, opp = 0, 1
    else:
        a, b = load(kind, noise), load("base")
        env.run([a, b] if seat == 0 else [b, a]); mine, opp = seat, 1 - seat
    last = env.steps[-1]
    return {"kind": kind, "draw": draw, "seed": seed, "seat": seat, "me": last[mine]["reward"], "opp": last[opp]["reward"],
            "status": [last[0]["status"], last[1]["status"]]}

if __name__ == "__main__":
    seeds = range(90000, 90000 + int(sys.argv[1]))
    jobs = [(k, 1313252087, "replay", 0) for k in ("recorded", "entry", "base", "net")]
    jobs += [(k, s, seat, 0) for k in ("entry", "base") for s in seeds for seat in (0, 1)]
    jobs += [("net", s, seat, d) for d in DRAWS for s in seeds for seat in (0, 1)]
    with mp.get_context("spawn").Pool(10, maxtasksperchild=4) as pool:
        res = []
        for i, r in enumerate(pool.imap_unordered(play, jobs), 1):
            res.append(r)
            if i % 25 == 0: print(f"{i}/{len(jobs)} games", flush=True)
    json.dump(res, open(os.environ.get("GAMES_OUT", "games.json"), "w"))
    print("--- the linked game (seed 1313252087), opponent replays its recorded actions")
    for r in sorted((r for r in res if r["seat"] == "replay"), key=lambda r: r["kind"]):
        print(f"  {r['kind']:9s} me {r['me']:.0f}  opponent {r['opp']:.0f}  margin {r['me']-r['opp']:+.0f}  {r['status']}")
    for d in DRAWS:
        m = [r["me"] - r["opp"] for r in res if r["kind"] == "net" and r["seat"] != "replay" and r["draw"] == d]
        print(f"  net, noise draw {d}: W {sum(v>0 for v in m)} L {sum(v<0 for v in m)} D {sum(v==0 for v in m)}")
    tab = {(r["kind"], r["seed"], r["seat"]): r for r in res if r["seat"] != "replay" and r["draw"] == 0}
    keys = sorted({k[1:] for k in tab})
    print(f"--- {len(keys)} games per agent against the base chassis ({len(seeds)} seeds, both seats)")
    for k in ("base", "entry", "net"):
        g = [tab[(k,) + x] for x in keys]; m = [r["me"] - r["opp"] for r in g]
        print(f"  {k:6s} W {sum(v>0 for v in m):3d} L {sum(v<0 for v in m):3d} D {sum(v==0 for v in m):3d} | mean score {st.mean(r['me'] for r in g):,.0f} | median margin {st.median(m):+,.0f} | bad status {sum(r['status']!=['DONE','DONE'] for r in g)}")
    for a, b in (("entry", "base"), ("net", "entry")):
        d = [tab[(a,) + x]["me"] - tab[(b,) + x]["me"] for x in keys]
        print(f"  paired score {a} - {b}: median {st.median(d):+,.0f}, mean {st.mean(d):+,.1f}, range {min(d):+,.0f}..{max(d):+,.0f}, zero in {sum(v==0 for v in d)}/{len(d)}")
