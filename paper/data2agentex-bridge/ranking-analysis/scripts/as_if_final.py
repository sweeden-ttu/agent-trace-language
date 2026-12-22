"""Where would submission 56568083 have finished had it been the team's final submission?
Uses only that upload, its byte-identical copies and other teams. The team's own two final submissions are not used.
Standard library only: python3 as_if_final.py"""
import io, contextlib, csv, statistics as st
with contextlib.redirect_stdout(io.StringIO()): exec(open(__file__.replace("as_if_final.py", "analyze.py")).read())
RATING = 2055.8; SAME_FILE = [56563247, 56568083, 56568689, 56570430]        # four uploads with the identical main.py
N = len(priv)

print("1. Its recorded rating, held to the end")
k = rank_of(RATING, pub); near = [priv[t]["rank"] for t in pub if t in priv and abs(pub[t]["rank"] - k) <= 25]
print(f"   final public leaderboard: rank {k:,} of {N:,} (top {100*k/N:.1f}%)")
print(f"   teams at public ranks {k-25}-{k+25} finished the final ranking at median {int(st.median(near)):,} (middle half {int(st.quantiles(near, n=4)[0]):,}-{int(st.quantiles(near, n=4)[2]):,})")

print("2. What happened to other teams that held such a rating and never submitted again")
old = {int(r["TeamId"]): r for r in csv.DictReader(open(f"{D}/public_leaderboard_2026-09-25.csv", encoding="utf-8-sig"))}
now = {int(r["TeamId"]): r for r in csv.DictReader(open(f"{D}/public_leaderboard.csv", encoding="utf-8-sig"))}
print(f"   leaderboard of 25 Sep 15:46 UTC: {len(old):,} teams; {RATING} would be rank {1 + sum(float(r['Score']) > RATING for r in old.values()):,}")
for width in (50, 100):
    band = [t for t, r in old.items() if abs(float(r["Score"]) - RATING) <= width and t in now and t in priv and t != US]
    frozen = [t for t in band if now[t]["LastSubmissionDate"] == old[t]["LastSubmissionDate"]]
    for label, sel in ((f"rated {RATING-width:.0f}-{RATING+width:.0f} on 25 Sep, never submitted again", frozen), (f"same band, submitted again", [t for t in band if t not in frozen])):
        if not sel: continue
        pr = sorted(priv[t]["rank"] for t in sel); sc = [float(now[t]["Score"]) for t in sel]; q = st.quantiles(pr, n=4) if len(pr) >= 4 else [pr[0], pr[len(pr)//2], pr[-1]]
        print(f"   {label:54s} {len(sel):4d} teams | final rank median {int(st.median(pr)):,} (middle half {int(q[0]):,}-{int(q[2]):,}; best {pr[0]:,}) | final rating median {st.median(sc):,.0f} | in top 6%: {sum(x <= 0.06 * N for x in pr)}")

print("3. Its own games (the four uploads of the identical file), against opponents that never submitted again")
same = [g for g in G if g["sub"] in SAME_FILE]; clean = [g for g in same if unchanged(g)]
for r in SAME_FILE: print(f"   {r} {SUBS[r]['file'][:28]:28s} games {sum(g['sub'] == r for g in G):4d} rating {SUBS[r]['public']}")
print(f"   all games {len(same)}, won {sum(g['res'] for g in same):g} | against unchanged opponents {len(clean)}, won {sum(g['res'] for g in clean):g}")
for lo, hi in ((1, 2000), (2001, 2300), (2301, 2600), (2601, 3500), (3501, N)):
    v = [g["res"] for g in clean if lo <= priv[g["tid"]]["rank"] <= hi]
    print(f"     opponents finishing {lo:,}-{hi:,}: " + (f"won {sum(v):g} of {len(v)}" if v else "none"))
n, k, lo, hi = crossing_rank(clean, priv); print(f"   rank at which it wins half its games: {k:,} (95% {lo:,}-{hi:,}) from {n} games")
e = [g for g in G if g["sub"] == ENTRY]; ec = [g for g in e if unchanged(g)]
print(f"   the entry's own 38 games: won {sum(g['res'] for g in e):g}; of its opponents, {len(ec)} never submitted again (won {sum(g['res'] for g in ec):g}); median final rank of the 33 beaten teams {int(st.median(sorted(priv[g['tid']]['rank'] for g in e if g['res'] == 1 and g['tid'] in priv))):,}")
later = [g for g in e if g["res"] == 1 and g["tid"] in priv and not unchanged(g)]
print(f"   beaten teams that submitted again afterwards: {len(later)} of 33, among them every one that finished in the top 2,000: {sorted(priv[g['tid']]['rank'] for g in later)[:8]}")
print(f"   best-finishing beaten team that never submitted again: {min([priv[g['tid']]['rank'] for g in ec if g['res'] == 1], default=None)}")
