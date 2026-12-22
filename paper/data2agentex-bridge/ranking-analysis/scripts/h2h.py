import os, sys, json, statistics as st, multiprocessing as mp
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
S = "/private/tmp/claude-503/s/877539897225/scratchpad"
FILES = {"entry": S + "/pkg56568083/main.py", "final": S + "/h2h/cand/main.py"}
if os.environ.get("MIRROR"): FILES["final"] = FILES["entry"]

def play(job):
    import logging; logging.disable(logging.CRITICAL)
    from kaggle_environments import make
    from kaggle_environments.agent import get_last_callable
    seed, seat = job
    a, b = (get_last_callable(open(FILES[k]).read(), path=FILES[k]) for k in ("entry", "final"))
    env = make("kaggriculture", configuration={"seed": seed}, debug=False)
    env.run([a, b] if seat == 0 else [b, a]); last = env.steps[-1]
    return {"seed": seed, "seat": seat, "entry": last[seat]["reward"], "final": last[1 - seat]["reward"], "status": [last[0]["status"], last[1]["status"]]}

if __name__ == "__main__":
    jobs = [(s, seat) for s in range(90000, 90050) for seat in (0, 1)]
    with mp.get_context("spawn").Pool(10, maxtasksperchild=4) as pool: res = list(pool.imap_unordered(play, jobs))
    json.dump(res, open(S + "/h2h/" + ("mirror" if os.environ.get("MIRROR") else "results") + ".json", "w"))
    m = [r["entry"] - r["final"] for r in res]
    print(f"entry vs final submission, {len(res)} games: W {sum(v>0 for v in m)} L {sum(v<0 for v in m)} D {sum(v==0 for v in m)} | median margin {st.median(m):+,.0f} | mean cash {st.mean(r['entry'] for r in res):,.0f} vs {st.mean(r['final'] for r in res):,.0f} | bad status {sum(r['status']!=['DONE','DONE'] for r in res)}")
