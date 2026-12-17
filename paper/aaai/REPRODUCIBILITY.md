# AAAI reproducibility checklist: draft answers

These answers follow the structure of the AAAI checklist. Copy them into the official `ReproducibilityChecklist.tex` from the author kit, which is uploaded separately from the paper.

**General**
- Conceptual outline and pseudocode for the method: **Yes** (Algorithm 1).
- Clear statement of which parts are opinion, hypothesis or speculation: **Yes** (Sections 6 and 7 mark which probes count as evidence and which hold by construction).
- Pedagogical references for less-familiar readers: **Yes** (Hopcroft et al. 2006).

**Theoretical contributions:** yes
- Assumptions and restrictions stated clearly and formally: **Yes**. For example, Theorem 3 assumes L(V) is non-empty and every emission is non-empty, and Proposition 4 assumes a percept-ignoring generator for its first claim.
- Novel claims stated formally: **Yes** (Propositions 1, 2 and 4, Theorem 3, Remark 1).
- Proofs of all novel claims: **Yes**, in the main text.
- Proof sketches or intuitions for complex results: **Yes**.
- Appropriate citations to theoretical tools: **Yes**.
- Theoretical claims supported by experiments: **Partial**. Only Theorem 3(4) (linear cost) is measured.
- Experimental code for theoretical claims: **Yes** (`scripts/paper_numbers.py`).

**Datasets:** yes (the released traces)
- Motivation for the chosen datasets: **Yes**.
- Novel datasets are described in the paper: **Yes** (`experiment_6/trace_language_start.csv`, `experiment_6/trace_language.csv`).
- Novel datasets will be public under a research licence: **Yes** (repository licence; use an anonymized mirror for review).
- Datasets drawn from existing literature: **NA**.
- Datasets not publicly available: **NA**.

**Computational experiments:** yes (timing only)
- Number and range of hyperparameter values tried: **NA**.
- Preprocessing code: **Yes**.
- Source code for experiments: **Yes**, in the supplement (`scripts/paper_numbers.py`, `framework/`).
- Code public upon publication under a research licence: **Yes**.
- Code commented, with references to the paper: **Yes**.
- Random seeds: **NA**. Timing is deterministic up to machine noise. Medians and IQRs are reported over 10,000 calls.
- Computing infrastructure: **Yes** (Python version and architecture are generated into Table 2).
- Evaluation metrics, formally described and motivated: **Yes** (median wall-clock time per call and per symbol).
- Number of algorithm runs used to compute each result: **Yes** (10,000).
- Analysis of experiments goes beyond single-dimensional summaries: **Partial** (median plus IQR, and a length-scaling check).
- Significance of performance differences assessed with statistical tests: **NA**. The paper makes no comparative claim.
- All final hyperparameters listed: **NA**.

**Not yet satisfied (see REVIEW.md, section 5):** the controlled LLM-guard experiment has not been run, so the paper makes no claim about task performance.
