# How submission 56568083 was built: evidence for the paper's Section 6

For the authors only. It names the team and local paths, so it must not go with an anonymous submission.

Times are Central (UTC-5) on 25 September 2026 unless marked. "Checked" means re-verified directly. "Reported" comes from the history search and was not re-checked. "Inferred" is a reading of indirect evidence.

## Bottom line

- No notebook produced the entry. It is an uploaded `submission.zip`, assembled by a Python build step: `build_muzero_on_hybrid.py` or `embed_muzero_weights.py` (inferred from the zip's layout). `kaggriculture_1_37_muzero/packaging/builder.py` does the same job, in a repository that starts on 27 September.
- 97.1% of the lines of its `main.py` (99.3% of the bytes) are the agent published in `haideptry/the-2965-master-hybrid-engine` (Apache 2.0), unchanged. Checked: the agent decoded from the 25 September copy of that notebook is byte-identical (SHA-256 `cda529cb6b359fc4…`) to the `main.py` of submission 56555905.
- The team added a 20-line header, a layer of about 200 lines that edits market orders, a `muzero/` package and a checkpoint.
- The network never ran in competition. The loader leaves `__file__` undefined, a `try` block swallows the error, and the planner stays `None`. Checked by re-running 15 games.

## Timeline

| Time | What happened | Evidence | Status |
|---|---|---|---|
| 10:46 | Team listed at 600.0, rank 6,057 of 10,006 | `oldNN.zip`, `leaderboard_intel/kaggriculture-publicleaderboard-2026-09-25T15:46:33.csv` | Checked |
| 11:01 | Public notebook downloaded, its agent decoded | `oldNN.zip`, `leaderboard_intel/kernels/haideptry_2965/`; Cursor transcript `c9e9764b` | Decode checked |
| 11:57 | That agent submitted unchanged (56555905, rated 2033.7) | Kaggle | Checked |
| 12:24 | Made the baseline to beat | Cursor transcript | Reported |
| 13:24–13:52 | An earlier package crashed at load: `name '__file__' is not defined` | Cursor transcript `e06107ab` | Checked |
| 14:09 onward | A version where the network could add hires and sales lost 0–8 | Cursor transcript `7dacd875` | Checked |
| 16:17–17:56 | The wheat opening and the wool and milk sales appear in `dist/main.py` | `oldNN.zip`; Antigravity scratch file names | File reported; Antigravity's part inferred |
| 20:35–20:46 | Distilling top players' moves lost 0–18; the gate build won 17–1 locally | Cursor transcript `de244e76` | Checked |
| 20:46–22:31 | No record found. SE land veto re-enabled, sales capped at 3 | Diff of the 17:56 build against the entry | Reported |
| 22:13, 22:27 | Checkpoints and `main.py` written | Zip member times | Checked |
| 22:31:55 | Uploaded (03:31:55 UTC on 26 September). Upload method unknown | Kaggle | Checked |

## The rating

| Submission | What it is | Rating |
|---|---|---|
| 56555905 | public agent alone | 2033.7 |
| 56563355 | byte-identical `main.py` | 1976.9 |
| 56563247 | with the team layer | 2021.1 |
| **56568083** | **the entry** | **2055.8** |
| 56568689 | same layer, other checkpoint | 2024.7 |
| 56570430 | same layer, no network | 2040.9 |

The entry played 38 rated games (33 wins, 5 losses), 03:35–05:40 UTC on 26 September.

"Top 6%" is a comparison of ratings, not a placement. 2055.8 would rank 559th (top 5.5%) on the 21 October public leaderboard, and in the top 14.5% of the one taken on the morning of 25 September. The team's final standing was rank 2,301 of 10,148 (top 23%), from later submissions.

Ranked as if it had been the final submission, the entry would have finished at about rank 2,300 to 2,550. Other teams rated 2,006 to 2,106 on 25 September that never submitted again finished at a median of 2,543, and none of 63 in a wider band reached the top 6%. The team's two final submissions also play like the entry: its file reproduces 14,379 of 14,380 recorded joint actions in 20 of their ladder games. Checked; details in `../ranking-analysis/README.md`.

## Notebooks and kernels

| What | When | Relation to the entry |
|---|---|---|
| `haideptry/the-2965-master-hybrid-engine` (public, not yours) | pulled 25 Sep | **Source of the core** |
| Your `kaggriculture-self-training` (DDQN, behaviour cloning) and `ImitationLearning.ipynb` | 29 Aug–13 Sep | None of their code is in the entry (reported) |
| Your caption benchmark notebooks | 17 Sep | Unrelated (reported) |
| Six multi-agent notebooks: `system-core`, `training-pipeline`, `weighted-network`, `market-actions`, `chores-heap-labor`, `sector-unlock-gate` | 28–29 Sep, after the entry | Checked: no competition engine, no `main.py` or submission output |
| `kaggriculture-muzero-post-mortem`, `kaggriculture-expert-playbook-agent` (both public) | 21 Oct | Written after |
| Trace-language and Nash notebooks | October | Written after (reported) |

No verifier, DFA or trace-language code is in the entry. The first such work found is dated 29 September.

## ns3

Searched over SSH on 22 December. Nothing there built or uploaded the file: no Kaggriculture file changed between 24 and 28 September, no coding-agent session covers those days, and there is no submit command and no copy of the zip. Its copy of `kaggriculture_1_37_muzero` is a clone from 29 September. All of this is reported.

## Problems in other files

- The submitted `main.py` opens with "Copyright 2026 Scott Weeden / Author: Scott Weeden" above 7,374 lines written by others. Correct it before sharing the file. The notebook author is not named in it at all.
- `~/Downloads/trace_language_of_agents_aaai_27_with_gameplay-v2.tex` says a "hybrid MuZero breakthrough" peaked at 2,055.8 and credits the learned macro policy in Episode 113579891. The network was never called in that game. It also gives the co-author's name as "Namin Akbar".
- `kaggriculture_1_37_muzero/docs/reference/glossary.md` says the opening was "Learned by MuZero". In the submitted code it is a fixed list (reported).
- The local league that was kept (`oldNN.zip`, `_eval_zip_league/…/worker.py`) does `import main`, which defines `__file__`. Local results therefore came from a different code path than Kaggle's. The script of the final 17–1 run is no longer on this Mac.

## Scripts in this folder

`fetch.sh` downloads the submission and replays (needs the Kaggle CLI signed in; no token is stored). `run.sh` regenerates `case_numbers.tex` through `case_checks.py`, `games.py` and `make_case_numbers.py`. Runs that load the planner fix the seed of its search noise and are repeated with 5 seeds; without that, their numbers changed from run to run.

`levels.py` and `make_level_numbers.py` produce `level_numbers.tex` for R2 and R4 of Section 6. They come from the session that refined the case study. `real_verifier_results.json` is the saved result of the learned-guard study of 29 September; its games were not re-run.

## Architecture measurements (Section 6, added 22 December 2026)

Scripts in `architecture/`. `trace_layers.py` re-executes the submitted file on recorded observations and attributes each change of the joint action to the layer that made it (15 games, 10,784 of 10,785 turns reproduced). `summarize_layers.py` gives `layers_summary.json`. `clock_dfa.py` fits the (part of season, hour) automaton, tests it leave-one-out and on the opponents, giving `clock_dfa.json`. `sched_lang.py` fits the same language to the schedules alone (99.2% of 116,676 played symbols permitted; 20 main-season schedules; median pair identical on 57% of turns). `ablate.py` plays truncated versions of the file against the complete public agent; `ablation_400.json` holds the first 20 seeds (90000 to 90019), both seats, 10 variants. The run was stopped there; 50 seeds were planned. `make_arch_numbers.py` writes `arch_numbers.tex`.
