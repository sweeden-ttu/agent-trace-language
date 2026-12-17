# Live HER coach over the agent event-trace language (GGA-DM-E05 + Drex Max)

Review of run `call-log-run/v2` (kernel `scottweeden/gga-dm-e05-drex-call-log`, 2 seeds x 4 games x 30 s,
250 Drex Max calls) and a design, with working code, for a second model that coaches the agent live
from its event trace: it rewrites the event alphabet and the prompts bound to alphabet symbols, raises
temperature/curiosity when no points are scored, and builds hindsight (HER) training data for a LoRA.

## 1. What v2 shows

| game | options | replies/30 s | Drex top option sent | worst no-change run | notes |
|---|---|---|---|---|---|
| asteroid_capitalist | 197 | 23-25 | 96% / 64% | 0 | seed 0 sent `fire at 94% 10%/30%` on 18 consecutive turns; stagnation never detected (moving starfield) |
| blarglike | 41 | 38 | 45% / 26% | 7 / 25 turns | turn-based; bumping walls costs battery; mean temperature 0.71 / 1.08 |
| cavebots | 189 | 25 | 8% / 12% | 16 / 24 turns | mean chosen-option probability 0.04-0.05: near-random clicking at temperature 1.16-1.38 |
| off_line | 39 | 38 | 97% / 95% | 1 | `tap Space` 30 of 76 turns; seeds 0 and 1 chose the same action on 92% of turns |

(Per seed, seed 0 / seed 1. Computed from `drex_calls.jsonl`.)

* **The monitor is uninformative for play quality.** All 8 traces are accepted, yet the reported public
  score is 0.132. The alphabet has only protocol symbols (CALL, REPLY_OK, ACCEPTED...), nothing about
  what an action *did*. The report says this itself ("Its check is syntactic").
* **No score signal anywhere in the log.** Every prompt has the game Brief describing the score, but no
  prompt or trace row says what the score is now, though the HUD shows it (e.g. blarglike's top bar).
* **Option count halves decision rate.** ~190-option questions take 1.03 s per reply vs 0.51 s at
  ~40 options, so cavebots/asteroid get 25 decisions per game instead of 38.
* **The anti-stagnation loop does not help.** 81 of 250 prompts carried "the screen has not changed
  for N turns", and the temperature schedule ramped, but in cavebots that only spread probability over
  ~190 click cells. Flat temperature is undirected exploration.
* **criteria were empty** on every question (`criteria_values_all_none: true`). Whether Drex Max
  scores better with criteria filled is worth one A/B run; not verified here.

## 2. Event-trace enhancement (alphabet v2)

`enhance.py` appends **outcome symbols** after each action, computed from the next observation:
`SCREEN_NEW, SCREEN_REVISIT, NO_CHANGE, STUCK, LOOP, SCORE_UP, SCORE_DOWN, LIFE_LOST, LEVEL_UP, MENU, GAME_OVER`,
plus `COACH_*` symbols recording every intervention. Score/lives/floor come from a pluggable `hud`
dict per observation (HUD reader to be added in the notebook: crop the HUD strip and OCR it, or diff it).

Replaying v2 with outcome-aware keywords (`required: progress = SCREEN_NEW | SCORE_UP`,
`forbidden: STUCK CALL REPLY_OK PICK_SAMPLED`) rejects 4 of 8 traces (both blarglike, both cavebots),
which matches what the frames show. Same Aho-Corasick policy, 22 automaton states instead of 16.

## 3. Trainer-editable alphabet (`alphabet.py`)

The coach / trainer LLM changes the alphabet only through `Alphabet.propose(edit)`:

* `add_symbol` of kind `macro` (a 1-8 step action sequence that becomes a new agent option),
  `derived` (a pattern over existing symbols, emitted when it completes, so the language stays regular),
  `goal` (a named HER goal) or `outcome`.
* `add_keyword` (required or forbidden), `retire_symbol` (its own symbols only).
* Refused: deleting/renaming base symbols, removing forbidden keywords, unknown symbols, more than 16 macros.
  So edits can only make the monitor stricter. Each edit bumps `version`; each trace row carries the
  version it was emitted under, and the monitor is rebuilt after each edit.

## 4. Live coach (`coach.py`)

Runs every turn on the outcome symbols. When no `SCORE_UP`/`LEVEL_UP` for `drought_turns` (6), it
escalates every `step_turns` (4):

1. **explore**: temperature +0.35, curiosity kappa +0.4, repeat penalty +0.25, then +0.15 each step
2. **prompt**: rewrites the editable strategy text bound to `QUESTION` (and adds a `LOOP` hint):
   "No points have been scored for N turns... choose an input of a different kind than {recent kinds}"
3. **alphabet**: applies up to 2 queued edits (macros HER mined *in this game*, or trainer-LLM edits)
4. **goal**: moves the HER goal down the ladder SCORE_UP -> SCREEN_NEW -> LEAVE

A score resets it: level 0, goal SCORE_UP, QUESTION prompt restored, knobs cool down over 3 turns.
The option grammar sentences Drex needs to parse labels are locked; only the strategy text is editable.

## 5. HER and the learners (`her.py`, `learner.py`)

* `her.relabel`: for each turn, the intended goal if it was hit within 4 turns, plus up to 2 hindsight
  goals sampled from outcomes that did happen later (weight gamma^delay), plus a negative example
  (weight -0.3) for actions followed by NO_CHANGE/STUCK/LOOP. v2 gives 444 examples (133 negative);
  none are "real" SCORE_UP because the log has no score.
* `her.mine_macros`: action n-grams that preceded progress at least twice -> macro edit proposals.
* **Tier A, in game** (`OptionBias`): per (game, screen key, option) logit bias updated from each new
  HER example and added to Drex's log-probs. No GPU; this is what can act within one 30 s game.
* **Tier B, between games / background thread** (`LoRAReranker`, untested): LoRA (r=16, all-linear) on
  a small second model that re-scores Drex's top-16 options for the goal-conditioned prompt; mixed with
  Drex as a product of experts (`mix`, beta), so Drex stays frozen. v2 peaked at 49.6 of 95 GiB, so a
  small model + adapter fits beside Drex. The same loss can LoRA Drex itself once its scoring forward is
  wired in. `TRAINER_EDIT_PROMPT` is the instruction for the trainer LLM's alphabet edits.

## 6. Prompt changes to try next (one per run, against v2)

1. Put the HUD in the state: `Score now: 5 (unchanged for 12 turns). Lives: 3.`
2. Say what the last input did: `Last input 'nudge ArrowUp': nothing moved (a wall?).`
3. Cut options to <= 40 from the Controls text (cavebots/asteroid: replace the 12x8 click grid with a
   two-stage region-then-cell question, or click targets at detected sprites).
4. Game-type rules in the strategy text: turn-based games never `hold`; asteroid: aim at ships, not the corner.
5. Fill Drex's `criteria` (e.g. "raises the score", "avoids losing a life").
6. Detect stagnation on the HUD/sprites, not the full frame (asteroid's background always moves).

## Run

```
python replay_v2.py drex_calls.jsonl drex_monitor.json out/   # enhanced_trace.csv, her_examples.jsonl, coach_events.csv
python -m pytest -q tests
```

## Kaggle notebook (Experiment 7)

`notebook/gga-dm-e05-drex-call-log.ipynb` is version 4 of the Kaggle kernel with the coach wired in: section 2b
(`CoachedAgent`, `OutcomeObserver`), outcome symbols recorded for every level in the play loop, a progress monitor
beside the unchanged monitor 1, and section 4b writing `drex_her_examples.jsonl`. `RUNS` plays levels 5, 6, 7 (seed 0)
and 7 (seed 1). Every code cell except Setup and the inference-server cell was dry-run against a stub game and a
random model; it has not run on Kaggle yet.

### Experiment 8: mode-switched adapters trained with Adam

Section 2c adds `AdapterAgent`: a three-state automaton over outcome symbols (START, PLAY, STUCK) selects one of three
low-rank adapters (rank 4, logit offset per option from the 16-dim screen embedding, added to Drex's log-probs).
Each adapter trains online with Adam on hindsight examples taken in its mode; mode changes are trace symbols
(`MODE_*`). It also stops counting novelty as progress in games where more than 80% of the first 10 inputs give a
new screen (Asteroid Capitalist's moving background in the level-7 run). `RUNS` = levels 7 and 8, 90 s per game.
Dry-run only against a stub game.

### STUCK mask (levels 7 and 8)

When the observer reports STUCK, the coach records which inputs did nothing on that screen. Before Drex is asked
again, those inputs are masked out of its reply (probabilities zeroed and renormalised, never all of them) and named
in the state line ("Stuck: these inputs did nothing on this screen and are not offered now: ..."), and temperature
over what is left is raised to `STUCK_TEMP` 1.0, plus `STUCK_TEMP_STEP` 0.25 per further STUCK turn, capped at 1.5.
Each mask turn emits `COACH_MASK` (alphabet now 43 symbols). The level-8 adapters learn from Drex's unmasked reply.
Dry-run only: 641 of 904 coached decisions were masked against the stub game.

### Ablation matrix (A0 to C1)

Section 3 now plays nine configs: single-factor changes from A0 (level 7) and B0 (level 8), switching the STUCK
mask, macro mining, the novelty guard (moved into the level-7 coach) and `ADAPTER_STEPS` (0, 1, 4, 8), with
`SEEDS = (0, 1, 2)` shared by every config, seeds as the outer loop, 90 s per game (about 2.7 h of play).
Section 4c writes `ablation_metrics.csv`, paired deltas by (game, seed) in `ablation_deltas.csv` and
`ablation_delta_summary.csv`, and `ablation_effects.png`. Sanity check in the stub dry-run: B1 (0 Adam steps)
reproduces A0 exactly and C1 reproduces A3, as they should with untrained adapters.

### Score from the screen (HudScore) and live-only monitor checks

The observations carry no score, so section 2b reads it from the frame with glyph templates rendered from matplotlib's
DejaVu fonts (no OCR engine, works offline). The four public games use fixed regions (`HUD_REGIONS`); other games are
searched for a number labelled like a score. A field arms after two frames in a row show a number, scene cuts
re-baseline it, and a change in the field's glyphs is SCORE_UP (or SCORE_DOWN). Arming emits `SCORE_SEEN` (alphabet
44) and switches the coach's progress signal and goal to points. Checked on v2 frames: Asteroid Capitalist's 10 money
changes in 16 frames and Blarglike's Score 1 -> 2 were detected with no false changes.

Section 4 no longer tests the monitor on hand-written traces. It runs the automaton event by event over every play
trace and asserts that its state matches a plain keyword search after every event.

### Score line in Drex's state

Once HudScore reads the score from the screen, Drex's state gets a `Score:` line each turn: it went up after the last
input, or no points for the last N inputs. This aligns the brief ("maximise the score") with what the coach tracks.

### Tests use live play only

`tests/test_drex_her.py` has no hand-written event sequences. Its fixtures are the Kaggle v2 run's own outputs
(`tests/fixtures/v2_*`: call and decision log without probability vectors, the event traces `events_of` wrote, the
monitor config and the monitor's recorded verdicts). The tests check that the monitor reproduces Kaggle's 8 verdicts
and matches a plain keyword search on every live trace, that trainer edits are guarded and act on live traces, that
the enhancer's outcome symbols follow the live observations, and that the coach escalates on the live droughts.
Run with `python -m pytest experiments/drex_her/tests`.
