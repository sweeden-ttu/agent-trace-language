# AAAI-27 version of the paper

Anonymous-submission source for **"A Trace-Language Theory of Agents: Goal-Driven Producers Guarded by Regular Verifiers"**, rewritten from `../main.tex` (IEEEtran) to the AAAI-27 format. The original IEEE source in `../` is unchanged.

| File | Purpose |
|---|---|
| `main.tex` | Paper source (AAAI-27 anonymous submission, about 5 content pages plus references) |
| `numbers.tex` | **Generated.** Every DFA, trace and timing number the paper quotes. Do not edit it by hand. |
| `refs.bib` | Curated bibliography: a subset of `../refs.bib` plus runtime-verification and agent-guard references |
| `REVIEW.md` | Critical review of the repo paper, and what this version changes |
| `REPRODUCIBILITY.md` | Draft answers for the AAAI reproducibility checklist |

## Build

The official style files are **not** committed. Download the AAAI-27 author kit from <https://aaai.org/authorkit27/> and copy `aaai2027.sty` and `aaai2027.bst` into this folder. Then run:

```bash
python ../../scripts/paper_numbers.py          # regenerate numbers.tex (about 10 s)
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

If the kit names its files differently (for example `aaai27.sty`), change the `\usepackage[submission]{aaai2027}` line and the matching `.bst` name.

Follow the kit's rules: no `hyperref`, `geometry`, `fullpage` or manual spacing changes. Limits are 7 content pages, plus up to 2 pages that may contain only references.
