import os, sys, json, multiprocessing as mp
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
S = "/private/tmp/claude-503/s/877539897225/scratchpad"
CAND = S + "/h2h/cand/main.py"; CORE = S + "/fam/56555905/x/main.py"
norm = lambda a: (a.get("farmer"), a.get("hands") or [], a.get("market") or [])

def loader(p):
    from kaggle_environments.agent import get_last_callable
    return get_last_callable(open(p).read(), path=p)

def replay(spec):
    path, seat = spec.rsplit(":", 1); seat = int(seat); rep = json.load(open(path)); fn = loader(CAND); n = same = 0
    for t in range(1, len(rep["steps"])):
        obs = dict(rep["steps"][t-1][0]["observation"]); obs.update(rep["steps"][t-1][seat]["observation"])
        a = fn(json.loads(json.dumps(obs)), rep["configuration"]); n += 1; same += norm(a) == norm(rep["steps"][t][seat]["action"])
    return n, same

def game(job):
    import logging; logging.disable(logging.CRITICAL)
    from kaggle_environments import make
    seed, seat = job; a, b = loader(CAND), loader(CORE)
    env = make("kaggriculture", configuration={"seed": seed}, debug=False); env.run([a, b] if seat == 0 else [b, a])
    last = env.steps[-1]; return seed, seat, last[seat]["reward"], last[1 - seat]["reward"]

if __name__ == "__main__":
    specs = []
    for line in open(S + "/repro3/episodes.txt"):
        eid, seat = line.split(); d = "replay113579891" if eid == "113579891" else "more/" + eid
        specs.append(f"{S}/{d}/episode-{eid}-replay.json:{seat}")
    with mp.get_context("spawn").Pool(10, maxtasksperchild=4) as pool:
        r = pool.map(replay, specs); g = pool.map(game, [(s, k) for s in range(90000, 90050) for k in (0, 1)])
    print(f"final-submission build re-executed on the entry's {len(r)} recorded games: {sum(s for _, s in r)} of {sum(n for n, _ in r)} joint actions identical to what the entry did")
    ref = {(x["seed"], x["seat"]): (x["me"], x["opp"]) for x in json.load(open(S + "/repro3/games.json")) if x["kind"] == "entry" and x["seat"] != "replay"}
    print(f"against the public agent: same two scores as the entry in {sum(ref[(s, k)] == (m, o) for s, k, m, o in g)} of {len(g)} games; final build wins {sum(m > o for _, _, m, o in g)}")
