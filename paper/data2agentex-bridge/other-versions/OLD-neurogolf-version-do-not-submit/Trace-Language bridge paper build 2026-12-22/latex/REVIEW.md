# Critical review: "A Trace-Language Theory of Agents" (repo paper, `paper/main.tex`)

Reviewed 2026-12-17 against `sweeden-ttu/agent-trace-language` at `974bb2d`. Every number below was produced by running the code (`scripts/paper_numbers.py`, `pytest`).

## Verdict

If submitted to AAAI as it stands (IEEEtran, about 12 sections), the paper would be **desk-rejected for format**. If it were reformatted but otherwise unchanged, it would be a **clear reject**, for three reasons:

1. **The formal core has errors.** These go beyond overclaiming.
2. **The headline numbers do not match the released code.** Some of them cannot be reproduced at all.
3. **The empirical probes mostly hold by construction.** They are not evidence.

The AAAI rewrite in `paper/aaai/` keeps the paper's question and framework. It fixes or retracts every item in sections 2 and 3 below. It replaces "Type-0 producer tamed by Type-3 consumer results in success" with a theorem that is narrower but correct, and adds one result that is actually new: the guarded loop with feedback.

## 1. Format (AAAI-27)

| Requirement | Repo paper | AAAI version |
|---|---|---|
| Official AAAI-27 kit (`aaai2027.sty`, `aaai2027.bst`) | IEEEtran | Uses the kit; the kit itself must be dropped into `paper/aaai/` |
| Anonymous, double-blind | Names, emails and TTU HPCC in the text; Kaggle URL contains the username | "Anonymous Submission"; no self-identifying URLs |
| 7 content pages + up to 2 pages of references | Roughly 15+ pages | See the build report in the PR |
| No `hyperref`, `geometry`, or manual spacing | Uses `hyperref`, `\resizebox` tables | Removed |
| Author-year citations through natbib | Numeric IEEE | natbib with `\citet`/`\citep` |
| Reproducibility checklist uploaded separately | None | Draft answers in `REPRODUCIBILITY.md` |
| Deadline | — | AAAI-27 full papers were due **July 28, 2026**. That date has passed, so the realistic targets are AAAI-28, an AAAI-27 workshop, IJCAI or AAMAS. |

## 2. Soundness problems in the theory

| # | Claim in repo paper | Problem | Fix in AAAI version |
|---|---|---|---|
| T1 | Thm 1: membership in `L(G) ∩ L(V)` "is decidable in linear time" (abstract, Thm 1, Cor 2) | **False.** Take `L(V) = Σ*`: the intersection is `L(G)`, which is undecidable for Type-0 `G`. The DFA decides only `L(V)`. | Prop 2 states the counterexample. The guard does not need to decide `L(G)`, because each trace arrives with the run that produced it. |
| T2 | "The realised machine is a linear-bounded automaton (Type-1)" (§1.4, §10.1, Lemma 1) | The paper's own Lemma 1 notes that `M[b,t]` is a finite-state machine. A machine with bounded tape and bounded time has a finite, and therefore regular, trace language. Calling it an LBA contradicts the lemma. | Corrected in §4: the bound is finite-state, and Type-0 is used only as an upper bound. |
| T3 | Thm 3 (derived sub-agents): "projection cannot raise class", so a Type-1 `optimizer` is derived by projection | **False for Type-1.** Context-sensitive languages are not closed under erasing homomorphism; every r.e. language is a homomorphic image of a CSL. | Remark 1. |
| T4 | Sub-agent class table (Tab. 1, Tab. 4) assigns Type-0/1/2/3 to columns of **one** CSV | A single finite string belongs to every class. The "structural inspection" caveat is there, but the tables still present the labels as results. | Removed. Remark 1 says why. |
| T5 | "Robinson 1949 / Davis–Putnam–Robinson 1961 established r.e. = Diophantine" | The theorem was completed by **Matiyasevich (1970)** (the MRDP theorem). DPR 1961 needed exponentiation. | Cited correctly. |
| T6 | The verifier-ladder paragraph says "any weaker class (Type-3, Type-2, Type-1) is a DFA-amenable extension" and calls Type-3 the "principled floor" | Garbled: Type-3 is the *ceiling* of what gives O(1) space, not the floor, and Type-2/1 are not DFA-amenable. | Table 2 restated. |
| T7 | The loop (Alg. 1) is "exactly a Type-0 step intersected with a Type-3 advance", so its output is `L(G) ∩ L(V)` | **False once rejections are fed back.** Feedback makes `G` a different agent. Counterexample: `L(G) = {ab}`, `L(V) = {ac}`; the intersection is empty, but the loop returns `ac`. | Prop 3. This is the most interesting technical point, and the old draft missed it. |
| T8 | Safety needs a "reject/error" state | A verifier that rejects only on explicit `REJECT` can commit a prefix with no accepting completion. The correct test is for dead states. (For this DFA, the dead states are exactly `REJECTED` and `ERROR`, so it happens to coincide.) | Thm 1 uses dead states. |
| T9 | LTL safety/liveness "satisfied by construction" | Liveness depends on termination, which the old loop gets from "the laptop's tape is finite". That is not a termination argument. | Explicit retry budget `k` and length budget `T`, giving a bound of `T(k+1)` queries. |

## 3. Paper vs. repository (verified by running code)

| Claim (repo paper) | What the code shows | Status |
|---|---|---|
| DFA has **13 states / 83 transitions** (abstract, Tab. 3, §9, §10, §11). The README says 13/76. | `framework/neurogolf_dfa_verifier.py`: **21 states, 159 transitions, 41 OpSymbols** | Wrong. Now generated by script. |
| Realised trace: **39 steps, 11 agents, 17 ops** | `experiment_6/trace_language.csv`: **46 steps, 13 agents, 25 ops** | Wrong. Now generated. |
| Trace "reaches SUBMITTED; verified by the DFA" | **Rejected** at step 46: op `PACKAGE` is not an OpSymbol, so the CSV does not even parse into the alphabet. | Fixed in this PR (`PACKAGE` → `PACKAGE_SUBMISSION`). It now ends in `SUBMITTED`, accepted. |
| Start trace is `L_0` over the verifier's alphabet | `trace_language_start.csv` uses `SAVE_MODEL`, which is **not** an OpSymbol | Disclosed in the paper, not edited. |
| P1: 0.684 µs/step, ±0.04, over 10⁴ calls | There was no timing script. | Added `scripts/paper_numbers.py`. It measures **≈0.66–0.71 µs/symbol** (Python 3.13, x86_64), with a median of ~30 µs per 46-step call. Timing over 46→1,472 symbols scales ×32.9 for ×32 input, which is linear. The old figure was plausible but unsourced. |
| P2: alphabet "expands by recursive enumeration" (9 → 17) | There are 17 new ops (not 9), and **all of them are predeclared members of the hand-written 41-symbol enum**. Nothing records an LLM proposing them. | Reframed as "by construction". |
| P3: 4 "emergent" agents | There are 6 new agent names. The repo paper itself admits they appear *because the DFA requires* `COSTED`/`PACKAGED`. | Circular; reframed. |
| P4: NeuroGolf 5793.14 and "top tertile" | 5793.14 is confirmed (submissions v27/v28 in `session-ses_1697.md`), but **398/400 tasks come from blended public bundles**, and no rank or team count is given. | Reported as an outcome, not attributed to the guard. |
| Spaceship Titanic 710/2,330, "≈30.5%, top tertile" | No submission ID, log or snapshot in the repo. Also, rank 710/2,330 is the top 30.5%, roughly the 70th percentile. | Dropped from the claims and listed as retracted. |
| "MLE-bench baselines AIDE/OpenHands/MLAB at 30–40th percentile on Spaceship Titanic" | No citation or source in the repo. | Removed. |
| `gemini-2.5-pro`, temperature 0.0, 8,192 tokens (Tab. 2) | No code in `experiment_6/` or `framework/` calls an LLM to produce the trace. The CSV was hand-edited across three commits (`0c3cd61`, `8caec7d`, `150696c`). | The paper now says the trace was assembled after the run. |
| `framework/tests`, `tests` | `pytest`: 8 passed | OK |

## 4. Contribution and positioning

- **Novelty.** The closure theorem is textbook, and the old paper concedes this. What is new and defensible is the **closed-loop analysis**: the guarantees that hold for a generator of any class (Thm 1), the impossibility of decidability for free (Prop 2), and the fact that feedback ≠ filtering (Prop 3). The rewrite leads with these.
- **Missing related work**, now added and checked: Schneider 2000 (security automata), Ligatti et al. 2005 (edit automata), Leucker & Schallhart 2009, Bauer et al. 2011 (LTL₃), Alshiekh et al. AAAI 2018 (**shielding**, the closest prior work, at the same venue), Toro Icarte et al. 2018 (reward machines), GuardAgent (ICML 2025), AgentSpec (arXiv 2503.18666), grammar-constrained decoding (Geng et al. EMNLP 2023), and MLE-bench (ICLR 2025).
- **Padding to cut.** Turing, Hilbert's tenth problem, Cook/Karp, Yao, Blum, LeCun–Bengio–Hinton, Pearl, McCarthy, Newell–Simon, Liskov, and the TLA+/LaTeX citation to Lamport do no work in the argument.

## 5. What still blocks acceptance after the rewrite

1. **No controlled experiment.** AAAI reviewers will still ask what the guard buys. The minimum study uses one LLM generator on 5–10 MLE-bench-Lite tasks with four arms (no guard, DFA, LLM judge, both), at least 5 seeds per arm, and reports score, violation rate, undetected faults, tokens, time and CIs. The existing `src/run_experiments.py` harness is a skeleton for this, but its `generator.py` sets `is_buggy = False` whenever feedback is given, which builds the result in, so it cannot be reused as-is.
2. **The trace must be recorded, not curated.** Instrument the pipeline so that tools, not the LLM, emit symbols.
3. **Anonymous artifact.** The repo, Kaggle links and `session-ses_1697.md` identify the author. Use anonymous.4open.science and strip the session log.
4. **Repo hygiene.** The README file map is stale, and Kaggle scratch files (`score*.py`, `temp_*`, zips, `submission.csv`) sit next to the paper artifact.

## Scores (AAAI scale, for the AAAI version in this PR)

Novelty 2/5 · Soundness 4/5 · Empirical support 1/5 · Clarity 4/5 · Reproducibility 4/5 (for the case study). **Overall: weak reject as a main-track paper, mainly for lack of evaluation. With the experiment in §5.1 it becomes a borderline-to-accept workshop or main-track paper.**
