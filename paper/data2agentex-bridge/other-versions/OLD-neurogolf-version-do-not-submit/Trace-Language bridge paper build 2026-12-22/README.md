# Paper for the Data2AgentEx bridge at AAAI-27: build notes

Prepared on 21 and 22 December 2026. Nothing in this folder has been submitted or sent to anyone.

On 22 December the corrected `paper/aaai/main.tex` and `paper/aaai/refs.bib` were committed (`48f10e5`) and pushed to GitHub as branch `aaai27-bridge-corrections` of `sweeden-ttu/agent-trace-language`. The branch is not merged: `stable` is still at `2d6b90e`. The style files and the PDF were not pushed.

## Summary

`bridge-paper-corrected.pdf` is the AAAI-format draft from GitHub, rebuilt with the official AAAI-27 author kit and corrected. It has 8 pages: about 6 pages of text and 2 pages of references. That fits the bridge's full-paper category (8 pages, references not counted). The PDF is anonymous.

The checks found no error that breaks the theory. The last one also ran Algorithm 1 on 45,000 random small generators and verifiers and found no case that violates Theorem 3 or Proposition 4. The checks did find statements in the case study and the related work that the repository or the cited sources do not support, and those are corrected. The corrections change what the paper says about your own work, so you and Dr. Namin need to read Section 6 and the last section, "Use of Generative AI", before anyone submits.

The bridge is optional. An accepted paper there is a talk or a poster, not a publication, and one author must attend in person.

## Files

| File | What it is |
|---|---|
| `bridge-paper-corrected.pdf` | The paper to upload, if you both agree. |
| `paper-as-on-github-official-style.pdf` | The GitHub draft with only the changes the official kit requires (5 pages), for comparison. |
| `changes-1-official-style-only.diff` | Those kit-only changes. |
| `changes-2-all-corrections.diff` | Every change from the GitHub draft to the corrected paper, text and references. |
| `latex/` | The paper's LaTeX source: the corrected `main.tex` and `refs.bib`, the generated `numbers.tex`, and the style files `aaai2027.sty` and `aaai2027.bst` from the kit. It builds on its own. `REVIEW.md` and `REPRODUCIBILITY.md` are copied from the repository as they are; both were written for the GitHub draft, before these corrections. |
| `AuthorKit27.zip` | The AAAI-27 author kit as downloaded from aaai.org. |

This is a packaged copy of the build, made on 22 December 2026 for OneDrive. It holds the paper only. The rest of the repository (the traces, the DFA code, `scripts/paper_numbers.py`, the session log) is on GitHub in `sweeden-ttu/agent-trace-language`; the files named in the sections below are there.

## Before the portal closes

The bridge site gives the deadline as 23 December "AoE". The OpenReview form itself is set to close at 05:00 UTC on 23 December, which is **Tuesday 22 December, 11:00 p.m. Central**. Use the earlier time.

1. **Dr. Namin agrees** to submit this paper with this author list.
2. **Every author has an OpenReview profile.** The form does not accept an author without one. A profile created with a university e-mail address is usually active quickly. One created with another address waits for manual approval, which can take days. Start here.
3. **Both of you read the paper** and confirm the statements in the next section.
4. **One of you can attend.** The bridge is in person only, on 16 and 17 February 2027 in Montréal. Registration is $115, or $55 for students, until 10 January 2027. Notification is on 10 January.
5. **Fill in the form** with the text under "Text for the OpenReview form", upload the PDF, and tick the two required confirmations. One shares the authors' e-mail addresses with the program chairs. The other allows the paper and the authors' names to be made public if the paper is accepted.

The call asks for the AAAI-27 author kit, a single PDF, and one of three lengths: full paper (8 pages), short paper (4 pages) or extended abstract (2 pages). References do not count. Papers are reviewed for relevance, technical or empirical substance, clarity to a cross-disciplinary audience, and discussion value.

If you plan to send this paper to NFM 2027 (abstract due 4 January, paper due 11 January), note that NFM asks for work "that has not been published or submitted elsewhere". A non-archival bridge talk is usually compatible with a later conference paper, but the bridge decision arrives on 10 January, one day before the NFM paper deadline. Ask Dr. Namin how he reads that rule.

## A note you could send Dr. Namin

This is a draft in your voice. Nothing has been sent. Change it as you like.

> Dr. Namin, the Data2AgentEx bridge at AAAI-27 takes submissions until Tuesday 22 December, 11 p.m. Central. I have the trace-language paper built in the AAAI-27 format, 8 pages, attached. The bridge is a non-archival talk or poster, and one of us would need to be in Montréal on 16 and 17 February. Could you tell me by Tuesday afternoon whether you want to submit it? If yes, two parts need your review: Section 6, which now describes the case study more cautiously, and the last section, on the use of generative AI. Each of us also needs an OpenReview profile.

## Statements only you and Dr. Namin can confirm

These sentences describe how the work was done. The repository supports each one as far as a repository can. Only the authors know whether they are true and complete.

1. **The last section, "Use of Generative AI".** AAAI allows AI assistance only if the paper documents it, and holds the authors responsible for all content. The section now reads:

   > At the authors' direction, an AI coding assistant (Claude Code, by Anthropic) drafted the text of this paper and the script that generates the values in Table 2 and the timings in the text, and corrected the packaging symbol of the realized trace (Section 6). The same assistant was later used to check the paper against that code and against the cited sources, and to revise the text. An LLM coding agent (OpenCode) was also used, at the authors' direction, to edit and run the competition notebook, to submit its output, and to edit the alphabet and DFA code. The authors are responsible for the entire content of the paper.

   - The first sentence comes from commit `4ea2710` of 17 December. It added the AAAI version, `numbers.tex` and `scripts/paper_numbers.py`, it renamed the trace's packaging symbol, and its message calls the text a rewrite of the earlier paper in the repository. If you wrote parts of the text yourself, or parts come from your earlier draft, change the sentence to say so.
   - The OpenCode sentence comes from the repository's `README.md` ("The producer is OpenCode BigPickle model.") and from `session-ses_1697.md`, which shows the agent submitting notebook versions 27 and 28 and editing the alphabet and DFA files.
   - The repository does not show whether another AI tool wrote the trace files, the 21-state DFA or the earlier draft. If one did, add it.

2. **How the traces were made** (Section 6, "Traces"). The paper says the realized trace "is not an instrumented log: it was written as a description of the pipeline, from the pipeline's notebook and its planned architecture", that its first version, of 34 steps, came after the scored runs, that eight of its steps come from the planned architecture and not from code that a run executed, and that the start trace "is a copy of a baseline-architecture table". Git shows the 34-step version committed on 5 June after the scored submissions, later versions of 39 and 46 steps, and a start trace that is a byte-for-byte copy of `pipeline_architecture_v1_baseline.csv`. Only you know whether any row was logged from a run.

3. **Which notebook produced the score** (Section 6, "Verifier", P4 and "What the guard checks"). The paper says the runs behind the score embedded a 13-state DFA with 83 transitions, and that in that notebook the DFA "could only print messages, or stop the run on a fixed symbol list before any graph was built". The exact notebook that produced versions 27 and 28 is not in the repository. These statements rest on the builder script shown in the session log just before version 27, on the commit made half an hour after those submissions, and on the run log of version 28. You know which version ran on Kaggle.

   By "the score" the paper means the score of notebook versions 27 and 28 on 5 June, the one printed in the GitHub draft. If you mean a later score, the sentences about the 13-state DFA and about the trace being written after the scored runs need checking again.

4. **The score** (P4). The GitHub draft printed the leaderboard score. The corrected paper withholds it, because a reviewer could look it up. It keeps the statement that the graphs for 398 of the 400 tasks came from public bundles, which is what the run log of version 28 records.

5. **Who built the verifier** ("Threats to validity"). "The alphabet and DFA were developed together with the pipeline, under the same authors' direction and partly by an LLM coding agent". The GitHub draft called the DFA and the start trace "hand-written". The repository cannot support that word, so it is gone.

6. **The timing machine.** The Table 2 caption says "Python 3.13.18, x86_64, 10,000 timed calls", and the Threats paragraph says timing "was measured on a different machine from the one that ran the competition pipeline". The caption values come from the repository's `numbers.tex`, added by the commit of 17 December. That commit was made from a cloud coding session, which is why the paper says the timing machine differs from the one that ran the competition pipeline. Confirm that this is right.

7. **"The files are withheld during anonymous review."** (Contribution 4.) The repository is public at the moment. See "Anonymity outside the PDF".

8. **"We have not run it, and this paper makes no claim that depends on it."** This is about the controlled experiment in Section 7.

9. **Nothing else is under review.** The form's confirmations and AAAI's rules assume that. An older version of the notebook in the repository describes an earlier paper as "Submitted to AAAI 2027". If any version of this work is under review anywhere, settle that with Dr. Namin first.

10. **Two removals made for anonymity.** The paragraph "Earlier claims we retract" pointed to your earlier draft, and the exact score identifies the team. Both can return in a final version if the paper is accepted.

## Changes you can undo

These are judgement calls, not corrections. Each can be reverted without affecting the rest.

- The new paragraph "Why this matters for agent experience data" at the end of the introduction. It ties the paper to the bridge's topics: trace schemas, executable checks, and traces as regression tests.
- The new related-work paragraph "Compiled gates for LLM agents" and the sentences on Botta et al., Ramadge and Wonham, LLM-Modulo, Safety Chip, Ferrando and Zhou. I recommend keeping them: two of these papers prove or measure something close to this paper's results, and a reviewer in this area will know them.
- The provenance sentence in "What the theory buys" ("In data terms this is a provenance requirement on the trace schema").
- The deleted aside on Hilbert's tenth problem in the preliminaries. Nothing else used it. Its two references remain in `refs.bib`.

Two references that a reviewer in runtime verification might expect were not added. Both exist and are relevant, and adding them is optional: Falcone, Fernandez and Mounier, "What can you verify and enforce at runtime?" (International Journal on Software Tools for Technology Transfer 14(3), 2012), and Progent (Shi et al., arXiv 2504.11703, 2025), the tool-call gate that Zhou (2026) audits.

## What changed from the GitHub draft, and why

`changes-2-all-corrections.diff` has the exact wording. This list gives the reason for each group.

### Format (mostly required by the official kit)

- Removed the `times`, `helvet` and `courier` packages and the manual page-size settings. The kit's style file sets them and forbids changing them.
- Rewrote Algorithm 1 with the `algorithm` and `algorithmic` packages that the kit uses, and added the caption style line from the kit's template.
- Removed a font-size change inside the `\op` macro and a `\sloppy`.
- The build comment now gives the command that writes no dates, banner or file ID into the PDF.
- Operation symbols such as `PACKAGED` are no longer hyphenated across lines.

### Theory (Sections 3 to 5)

- Definition 1 now says accepting configurations are halting. The proof of Proposition 4 needs it.
- The claim that two agents with the same trace language are indistinguishable is limited to a monitor that sees only complete accepted traces. Proposition 4 shows a feedback monitor can separate them, and the text now gives that example.
- The rejection percept `reject(s, w)` is defined, and `L(G)` is defined as the language of the generator without feedback.
- Algorithm 1 aborts when the generator has no step. The text notes that a returned trace can be longer than `T`.
- Theorem 3, item 3, is now a query bound for finite `k` and `T`, and its proof counts the queries correctly. The draft called it "termination", which the loop does not guarantee if a query never returns.
- The dead-state test is credited to earlier work (Bauer, Leucker and Schallhart 2011; Safety Chip; ContrAgent).
- Proposition 4 excludes the empty trace, defines "ignores percepts", states the conditions `k ≥ 1` and `T ≥ 2`, and has a correct two-step example. A note explains why `k ≥ 1` is needed. An undefined symbol and an uncited claim that the literature conflates the two compositions are gone.
- "Which verifier class?" now separates two questions: membership of a complete trace (Table 1) and the per-proposal prefix test of Algorithm 1. It shows that the prefix test is undecidable for some context-sensitive guards. The sentence on LLM judges says what is actually the case: the judge is not given as an automaton, so the theorem does not cover it.
- "Verified composition" is renamed "post-filtered composition", so that "verified" is not read as a guarantee.
- The physical-agent note defines its symbols, which clashed with Definition 1.
- The abstract, the contributions list and the conclusion now state the same results as the theorems.

### Related work and references

- Koohestani et al.: the 2025 and 2026 versions are cited separately, and each is described as it describes itself.
- Schneider (2000), Ligatti et al. (2005) and Bauer et al. (2011) are described by what they prove. The draft's wording did not match the sources.
- GuardAgent and AgentSpec are described from their published versions.
- Sixteen works are newly cited. Each was checked at its source: Chomsky (1959), Kuroda (1964), Hopcroft and Ullman (1979), Ramadge and Wonham (1987), Safety Chip (2024), LLM-Modulo (2024), Botta et al. (2025), the second version of Koohestani et al. (2026), Praetor, ContrAgent, NOMOS, MENTOR, CEDAR, Cho et al., Ferrando and Zhou (all 2026).
- The paper now says plainly what is not new. Ferrando (2026) proves prefix safety for any prefix-closed safety language, which for a regular language is the prefix-closed case of Theorem 3(1). Schneider (2000, Section 4) already discusses notifying the monitored program so that it can substitute another step. Several 2026 systems gate tool calls with a compiled monitor and report rejections to the agent. The paper's claim is limited to the comparison of a gated retry loop's output with `L(G) ∩ L(V)`.
- Reference fixes: the authors of Formal-LLM; the venues and pages of GuardAgent, AgentSpec, MLE-bench and the reward-machines paper; the edition of Hopcroft, Motwani and Ullman.

### Case study (Section 6)

- The task paragraph no longer says the pipeline prevents packaging an unverified graph. The DFA accepts that sequence.
- The verifier paragraph lists the 21 states exactly, describes two extra conditions in the implementation, and says which DFA the runs behind the score embedded.
- The traces paragraph says how and when each trace was written, that the realized trace covers 4 of the 400 tasks, and that eight of its steps and its per-task build steps describe planned work.
- P1 says what was timed: a bare transition-lookup loop for the linearity figure. The sentence comparing the cost with an LLM call is gone, because no LLM call was measured.
- P2 and P3 say that the new symbols, the new roles and the accepted verdict hold by construction.
- P4 withholds the score and says the DFA did not select or change the submitted graphs.
- "What the guard checks" says what the DFA rejects and what it accepts, that it does not read task identifiers, how the notebook behind the score used the DFA, and that the trace's packaging step was mislabelled and then corrected.

### Discussion, conclusion and disclosure

- The threats paragraph says the verifier is not an independent specification of the pipeline.
- The conclusion says the guard "rejects some, but not all, ordering errors".
- The AI-use statement is a section of its own before the references.

## Text for the OpenReview form

**Title**

A Trace-Language Theory of Agents: Goal-Driven Producers Guarded by Regular Verifiers

**Keywords**

trace languages; runtime verification; deterministic finite automata; LLM agents; tool-call guardrails; Chomsky hierarchy; executable checks; agent traces

**TL;DR** (214 characters; the limit is 250)

A DFA guard in an agent's retry loop guarantees prefix safety, sound outputs, bounded queries and O(1) per-symbol monitoring for any generator, but feeding rejections back means outputs need not lie in L(G) ∩ L(V).

**Abstract** (1,765 characters; the limit is 5,000)

Recent work asks whether LLM agents are “just automata” and maps agent memory architectures onto the Chomsky hierarchy. We ask the follow-on engineering question: when an unrestricted goal-driven agent (a generator G) is paired with a deliberately weak verifier V, what does the verifier's class guarantee about the composed system? We identify an agent with its trace language, the set of strings of effectful operations its accepting runs can emit, and study a guarded loop in which a deterministic finite automaton (DFA) admits or rejects each operation the agent proposes and reports each rejection back to it. Three results follow. First, the regular guard gives guarantees that do not depend on the generator's class: every committed prefix can still be extended to a trace the verifier accepts, every returned trace is accepted by the verifier, and monitoring costs O(1) per symbol. Second, the guard does not make membership in the post-filtered language L(G) ∩ L(V) decidable, even though each Chomsky class is closed under intersection with a regular language. Third, once rejections are fed back to the generator, the loop's output need not lie in L(G) ∩ L(V) at all; post-filtering and feedback are different compositions. We illustrate the framework on a case study, a 21-state, 159-transition DFA written for an ONNX-synthesis pipeline built for the NeuroGolf ARC-AGI competition (the competition notebook embeds a smaller DFA of its own). A 46-step trace of the pipeline, written as a description rather than logged from a run, is accepted at a cost of 0.66 µs per symbol, and a bare transition-lookup loop takes 31.3 times as long on a 32-fold longer input. We state plainly which parts of the case study are evidence and which hold by construction.

## Anonymity outside the PDF

The bridge's call states no anonymity rule. The form shows the authors only to the organisers, and the kit's submission mode prints "Anonymous submission", so the PDF is anonymous as a precaution. It contains no names, affiliation, repository address, team name or score, and its metadata holds no dates or author.

A reviewer who searches the title would still find you:

- The GitHub repository is public, and its GitHub Pages site carries the paper's title.
- The repository holds a copy of the paper with the exact score.
- The repository's `kernel-metadata.json` marks the Kaggle notebook as public. I did not check the notebook on Kaggle.

If you want the submission to be anonymous in practice, make the repository, the Pages site and the notebook private until the notification on 10 January. A different title would break the most direct link, but the case-study details would still match the public notebook. That is your decision, and nothing was changed.

## What was not checked

- Where exactly Hopcroft and Ullman (1979) state the two closure facts cited to it. I could not get the book's text, so it is cited without theorem numbers.
- The timings were not measured again for this build. They are the values in the repository's `numbers.tex`, and they depend on the machine. The counts in Table 2 were recomputed from the repository's files and match.
- The journal texts of Ligatti et al. (2005) and Bauer et al. (2011) are behind a paywall. The statements about them were checked against the technical reports of the same titles. For Ramadge and Wonham (1987) only the abstract was read.
- Kaggle itself: the notebook's visibility and the leaderboard.
- OpenReview: whether either author already has a profile. I cannot sign in, create an account or submit for you.
- Your e-mail.

## An honest expectation

A separate review pass, written the way a bridge reviewer would write it, rated the previous version a borderline accept as a poster and not strong enough for a talk. The theory is sound but modest, and the case study is an illustration, not an evaluation. The paper says so itself, which is the right way to present it.

## Rebuilding the PDF

```bash
cd latex
P='\pdfinfoomitdate=1 \pdfsuppressptexinfo=-1 \pdftrailerid{} \input{main}'
pdflatex "$P" && bibtex main && pdflatex "$P" && pdflatex "$P"
pdfinfo main.pdf
```

`numbers.tex` is generated by `scripts/paper_numbers.py` in the repository. Do not rerun that script before uploading. It rewrites `numbers.tex`, and its timing values depend on the machine.

To put the corrected text into your own checkout, merge the GitHub branch `aaai27-bridge-corrections`, or copy `latex/main.tex` and `latex/refs.bib` over the files in `paper/aaai/`. The style files `aaai2027.sty` and `aaai2027.bst` come from the kit and are not committed to the repository.
