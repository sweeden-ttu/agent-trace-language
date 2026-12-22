"""Reproduces every ranking number in ../README.md from ../data. Standard library only: python3 analyze.py"""
import collections, csv, json, math, os, random, statistics as st

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
P = json.load(open(f"{D}/private_leaderboard.json"))          # [teamId, name, lastSubmission, score], best first
priv = {t[0]: {"rank": i + 1, "score": t[3], "last": t[2], "name": t[1]} for i, t in enumerate(P)}
pub = {int(r["TeamId"]): {"rank": int(r["Rank"]), "score": float(r["Score"])} for r in csv.DictReader(open(f"{D}/public_leaderboard.csv", encoding="utf-8-sig"))}
G = json.load(open(f"{D}/games.json")); SUBS = {m["ref"]: m for m in json.load(open(f"{D}/subs.json"))}
US, ENTRY, FINAL = 16740263, 56568083, [56684406, 56653523]
FAMILY = [56555905, 56563247, 56563355, 56568083, 56568689, 56570430]     # the 25-26 Sep submissions of the same core

def unchanged(g):                       # the opponent team submitted nothing after this game
    return g["tid"] in priv and priv[g["tid"]]["last"][:19] <= g["t"][:19]

def theta(games, c, board):             # strength whose expected wins equal the observed wins
    beta = [board[t]["score"] for t, _ in games]; won = min(max(sum(r for _, r in games), 0.5), len(games) - 0.5)
    lo, hi = -5000.0, 15000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        exp = sum(1 / (1 + math.exp(-max(min((mid - b) / c, 50), -50))) for b in beta)
        lo, hi = (mid, hi) if exp < won else (lo, mid)
    return lo

def fit_scale(board):
    groups = collections.defaultdict(list)
    for g in G:
        if g["tid"] in board: groups[g["sub"]].append((g["tid"], g["res"]))
    groups = [v for v in groups.values() if len(v) >= 30]
    def loglik(c):
        total = 0.0
        for games in groups:
            th = theta(games, c, board)
            for t, r in games:
                p = 1 / (1 + math.exp(-max(min((th - board[t]["score"]) / c, 30), -30)))
                total += r * math.log(p + 1e-12) + (1 - r) * math.log(1 - p + 1e-12)
        return total
    return max((50 * 1.12 ** i for i in range(30)), key=loglik)

def rank_of(score, board):
    return 1 + sum(1 for t, v in board.items() if t != US and v["score"] > score)

def by_team(games, board):
    out = collections.defaultdict(list)
    for g in games:
        if g["tid"] in board: out[g["tid"]].append(g)
    return out

def strength_rank(games, c, board, B=400):
    teams = by_team(games, board); pairs = {k: [(g["tid"], g["res"]) for g in v] for k, v in teams.items()}
    flat = [x for v in pairs.values() for x in v]; rng = random.Random(1); keys = list(pairs)
    boot = sorted(theta([x for k in rng.choices(keys, k=len(keys)) for x in pairs[k]], c, board) for _ in range(B))
    return len(flat), rank_of(theta(flat, c, board), board), rank_of(boot[int(.975 * B)], board), rank_of(boot[int(.025 * B)], board)

def crossing(games, board):             # monotone win rate against opponent rank: the rank where it reaches one half
    blocks = []
    for x, y in sorted((board[g["tid"]]["rank"], g["res"]) for g in games if g["tid"] in board):
        blocks.append([y, 1, x])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] >= blocks[-1][0] / blocks[-1][1]:
            s, n, _ = blocks.pop(); blocks[-1][0] += s; blocks[-1][1] += n
    return next((a for s, n, a in blocks if s / n >= 0.5), len(board))

def crossing_rank(games, board, B=600):
    teams = by_team(games, board); keys = list(teams); rng = random.Random(1)
    boot = sorted(crossing([x for k in rng.choices(keys, k=len(keys)) for x in teams[k]], board) for _ in range(B))
    return sum(len(v) for v in teams.values()), crossing(games, board), boot[int(.025 * B)], boot[int(.975 * B)]

print(f"teams ranked: {len(P):,}; 4H final rank {priv[US]['rank']:,}, public {pub[US]['rank']:,}")
print(f"ladder games {len(G):,}: won {sum(g['res'] == 1 for g in G):,}, lost {sum(g['res'] == 0 for g in G):,}, tied {sum(g['res'] == 0.5 for g in G)}; opponent teams {len({g['tid'] for g in G}):,}")
for label, sel in (("any 4H submission", G), ("the entry", [g for g in G if g["sub"] == ENTRY])):
    ids = {g["tid"] for g in sel if g["res"] == 1}; r = sorted(priv[t]["rank"] for t in ids if t in priv)
    print(f"beaten by {label}: {len(ids):,} teams ({len(r):,} ranked), best #{r[0]}, median #{int(st.median(r)):,}, top 100: {sum(x <= 100 for x in r)}, top 559: {sum(x <= 559 for x in r)}, at or above 4H: {sum(x <= priv[US]['rank'] for x in r)}")
fam = [g for g in G if g["sub"] in FAMILY]; still = [g for g in fam if unchanged(g)]
c = fit_scale(priv); print(f"\nstrength fit, scale {c:.0f}: games | rank (95%)")
for label, sel in (("the entry alone", [g for g in G if g["sub"] == ENTRY]), ("same code, all opponents", fam), ("same code, opponents unchanged", still),
                   *[(f"check: {SUBS[r]['file'][:28]}", [g for g in G if g["sub"] == r]) for r in FINAL]):
    n, k, lo, hi = strength_rank(sel, c, priv); print(f"  {label:42s}{n:5d} | {k:5,} ({lo:,}-{hi:,})")
for s in (257, 441):
    print(f"  same code, all opponents, scale {s}:       {strength_rank(fam, s, priv, B=2)[1]:,}")
print("50% win point: games | rank (95%)")
for label, sel in (("same code, all opponents", fam), ("same code, opponents unchanged", still), *[(f"check: {SUBS[r]['file'][:28]}", [g for g in G if g["sub"] == r]) for r in FINAL]):
    n, k, lo, hi = crossing_rank(sel, priv); print(f"  {label:42s}{n:5d} | {k:5,} ({lo:,}-{hi:,})")
better = [g for g in still if priv[g["tid"]]["rank"] < priv[US]["rank"]]
print(f"  unchanged opponents ranked above 4H: {len(better)} games against {len({g['tid'] for g in better})} teams, won {sum(g['res'] for g in better):g}; best such opponent #{min(priv[g['tid']]['rank'] for g in still):,}")
print("\nfinal submissions:")
for r in FINAL:
    m = SUBS[r]; v = [g for g in G if g["sub"] == r]
    print(f"  {r} {m['file'][:36]:36s} sent {m['date'][:16]} games {len(v):4d} public {m['public']} private {m['private']} -> rank of that score {rank_of(float(m['private']), priv):,}")
e = SUBS[ENTRY]; print(f"  entry {ENTRY} sent {e['date'][:16]} public {e['public']}; that rating on the final public board: rank {rank_of(float(e['public']), pub):,}")
