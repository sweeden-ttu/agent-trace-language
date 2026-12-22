# Bridge paper with a refined case study

A copy of `../Trace-Language bridge paper with Kaggriculture case study 2026-12-22`, with Section 6 extended. The original folder is unchanged. Nothing here has been submitted, committed or pushed. The earlier README still applies: deadline, statements to confirm, and anonymity.

`bridge-paper-refined.pdf` has 9 pages: the text ends on page 7 and the rest is references. The bridge allows 8 pages, not counting references. `changes-4-refined-case-study.diff` shows every change to the text.

## What was added to Section 6

**R2, from controllers to hands (Table 3).** Measured over the 15 recorded games.

| Level | Finding |
|---|---|
| Macrocontroller (router) | One opening schedule, one of 6 schedules from day 7, one closing schedule from day 28 |
| Microcontroller (wrappers) | Units ran as scheduled in 77% of turns, market orders in 65% |
| Farmer | One more scheduled unit. It does not direct the hands or write their lists |
| Hands | 4,068 daily lists. No two hands hired on the same day shared one, and 96% of hand operations came from the schedule |

**R4, a guard learned from winners (Table 4).** This is the 576-game study from `kaggriculture_1_37_muzero/notebooks`.

- It rejects 1.1% of held-out winners' days and 1.6% of losers' days. On the 15 recorded games it rejects 89 of 450 winners' days and 86 of 450 losers' days.
- Enforced, it lowered the margin of three of four agents. The core went from 7 wins in 48 games to none.
- The study's "2033" agent is byte-identical to the paper's core, so R4 is about the same program as R1 to R3.

R2 in the earlier version is now R3. The abstract, contribution 4, "Threats to validity", "The experiment this framework needs" and the conclusion were changed to match, and Garcia and Vidal (1990) was added.

## Claims the evidence does not support

- That farmers build harnesses for their hands, or that hands are autonomous agents. One program issues every order.
- That the architecture is new, or yours. The router and the wrappers that repair the schedule are the public agent's.
- That the number of hands is unlimited in practice. The most hired in one day was 14.

## For the authors to confirm

1. **The learned-guard study was not re-run here.** Its results file was read as saved on 29 September 2026, and the logs behind it were not re-checked.
2. **Overlap.** The study also appears in the longer draft in `kaggriculture_1_37_muzero/notebooks/sec`. If that draft is under review anywhere, settle the overlap with Dr. Namin before submitting this one.
3. **Hypothesis K5.** That draft says the study predicted that the guard would separate winners from losers and would not reduce margins. Both predictions failed. The paper reports the results but not the prediction, because no dated record of it was checked.
4. **Its games import agents as modules**, so a planner could load there that did not load in competition. The paper says so.

## Rebuilding the new numbers

```bash
cd case-study
python levels.py ENTRY_MAIN_PY REPLAY_DIR episodes.txt LANGUAGE_JSON levels.json
python make_level_numbers.py levels.json real_verifier_results.json ../latex/level_numbers.tex
```

`fetch.sh` downloads the entry and the replays, but into one folder per game; put the replay files in a single folder for `levels.py`. `LANGUAGE_JSON` is `real_verifier_language.json` in `kaggriculture_1_37_muzero/notebooks/kaggle_notebook_data/meta`. The PDF builds with the commands in the earlier README.
