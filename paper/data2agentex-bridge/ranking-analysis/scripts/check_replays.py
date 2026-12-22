import os, sys, json, glob, multiprocessing as mp
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
S = "/private/tmp/claude-503/s/877539897225/scratchpad"
FILES = {"final": S + "/h2h/cand/main.py", "entry": S + "/pkg56568083/main.py"}
norm = lambda a: (a.get("farmer"), a.get("hands") or [], a.get("market") or [])

def run(job):
    import logging; logging.disable(logging.CRITICAL)
    from kaggle_environments.agent import get_last_callable
    eid, seat = job
    rep = json.load(open(glob.glob(f"{S}/finalrep/data/{eid}/*.json")[0]))
    out = {"id": eid, "n": len(rep["steps"]) - 1}
    for name, path in FILES.items():
        fn = get_last_callable(open(path).read(), path=path); same = 0
        for t in range(1, len(rep["steps"])):
            obs = dict(rep["steps"][t-1][0]["observation"]); obs.update(rep["steps"][t-1][seat]["observation"])
            same += norm(fn(json.loads(json.dumps(obs)), dict(rep["configuration"]))) == norm(rep["steps"][t][seat]["action"])
        out[name] = same
    return out

if __name__ == "__main__":
    jobs = [(int(a), int(b)) for a, b in (l.split() for l in open(S + "/finalrep/picked.txt"))]
    with mp.get_context("spawn").Pool(6, maxtasksperchild=1) as pool: res = pool.map(run, jobs)
    N = sum(r["n"] for r in res)
    for name, label in (("final", "final-submission build"), ("entry", "the entry's file")):
        print(f"{label:24s} re-executed on {len(res)} ladder games of the final submission: {sum(r[name] for r in res):,} of {N:,} joint actions identical to the record; fully identical games: {sum(r[name] == r['n'] for r in res)}")
    for r in res:
        if r["final"] != r["n"] or r["entry"] != r["n"]: print("   ", r)
