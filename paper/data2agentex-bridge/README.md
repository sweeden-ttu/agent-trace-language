# Data2AgentEx bridge paper (AAAI-27)

Submit `bridge-paper.pdf` (8 pages, text ends on page 7, anonymous). The OpenReview form closes Tuesday 22 December 2026, 11:00 p.m. Central.
`paper-as-on-github-official-style.pdf` is the same file. The abstract to paste into the form is `openreview-abstract.txt`.

## What Section 6 now says

The case study is about the agent's architecture, not about how it was built.

- Macrocontroller: picks a recorded season-long schedule (one opening, one of 20 main seasons chosen by the first two shops, one closing).
- Microcontroller: 66 rule layers that edit the schedule every turn; 40 of them changed something in the 15 recorded games, 24 of those market orders only.
- Clock language (Table 2): which operations occur at which hour of the day and in which part of the season, drawn as one row of bars per operation. As a 72-state automaton it accepts 98.5% of the turns of games it was not fitted to.
- What each level adds (Table 3, 40 seeded games per row against the complete public agent): the schedule alone loses all 40 (median margin about -8,500); with 23, 35, 43 and 57 layers the deficit shrinks to about -4,200, -3,800, -1,800 and -1,100; all 65 draw; the 66th layer (ours) wins 92 of 100.
- Features compared (Table 4): schedule repair, sale timing, crops and inputs, livestock, storage at day end, first and last day.
- Benefits in the theory's terms (R3): prefix safety by construction, a bounded answer to every failure, feedback only at the market level, and a language that identifies the architecture.

## Things a co-author should check before submitting

1. Both control levels are a public agent by another competitor, used unchanged; the paper says so in one sentence and cites it. Only the last layer is ours.
3. The game has one 30-day season, so "season" rules are given for its opening (days 1-6), main part and closing (days 28-30).
4. "Begin watering in the morning" holds as a tendency (first watering at a median hour of 8, before noon on 63% of hand-days); the strict rules are the empty cells of Table 2.
5. The sections on the planner that did not load, the three-state monitor and the guard learned from winners were removed from the paper. The previous build is in `other-versions/superseded-kaggriculture-builds/build-before-architecture-rewrite/`.
6. The paper states the entry's ladder record: 33 of 38 games won, a win over a team that finished 20th, and a rating of 2,056 that only 558 of 10,148 teams exceeded at the end (top 6%).

## Folders

- `source/`: clone of the paper repository with the edits (nothing committed or pushed since `48f10e5`). Build in `source/paper/aaai`.
- `case-study/`: scripts and results; `case-study/architecture/` holds the new ones (layer tracing, clock automaton, level ablation games, number generator).
- `ranking-analysis/`: the leaderboard analysis.
- `bridge-paper-package/` and `bridge-paper-package.zip`: PDF, abstract, TeX sources that build on their own, and the case-study scripts, for OneDrive.
- `changes-*.diff`: edits in order; `changes-6` is the architecture rewrite, `changes-7` the version that leads with what stands out.
- `other-versions/`: older builds, including the NeuroGolf version (do not submit).
