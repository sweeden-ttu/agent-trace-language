# Paper for the Data2AgentEx bridge at AAAI-27: build notes

Prepared on 21 and 22 December 2026. Nothing in this folder has been submitted or sent to anyone.

**Git.** The earlier corrections (with the NeuroGolf case study) are on GitHub as branch `aaai27-bridge-corrections` of `sweeden-ttu/agent-trace-language` (`48f10e5`, not merged). The new multi-agent case study is **not committed or pushed**.

## Read this first

The case study is now about your Kaggriculture entry (submission 56568083), as a multi-agent system. The records do not support the story "a notebook created a top-6% entry", and the paper says what they do support:

- **No notebook produced the entry.** LLM coding agents assembled a zip file on 25 September.
- **97.1% of its `main.py` lines (99.3% of bytes) are another competitor's public agent, unchanged**: `haideptry/the-2965-master-hybrid-engine`, Apache 2.0. The paper cites it.
- **Your network never ran in competition.** `__file__` is undefined under Kaggle's loader and a `try` block hid the error.
- **"Top 6%" is a comparison of ratings, not a placement.** 2055.8 would rank in the top 5.5% of the final public leaderboard, and in the top 14.5% of the one from the morning of submission. Your team finished rank 2,301 of 10,148 (top 23%) with later submissions.

**Do not submit the other draft as it is.** `~/Downloads/trace_language_of_agents_aaai_27_with_gameplay-v2.tex` says a "hybrid MuZero breakthrough" peaked at 2,055.8 and credits a learned policy in Episode 113579891. The network was never called in that game. It also gives the co-author's name as "Namin Akbar".

Evidence for each point is in `case-study/PROVENANCE.md`.

## Files

| File | What it is |
|---|---|
| `bridge-paper.pdf` | The paper to upload, if you both agree. 8 pages, about 6 of text and 2 of references. |
| `previous/` | The version before this one, with the NeuroGolf case study, and its build notes. |
| `changes-3-case-study.diff` | Every change from that version to this one. |
| `changes-2-all-corrections.diff` | Every change from the GitHub draft (`2d6b90e`) to this paper. |
| `changes-1-official-style-only.diff`, `paper-as-on-github-official-style.pdf` | The GitHub draft with only what the official kit requires, for comparison. |
| `case-study/` | Scripts and results behind Section 6, and `PROVENANCE.md`. |
| `latex/` | The paper's source. It builds on its own. |
| `AuthorKit27.zip` | The AAAI-27 author kit from aaai.org. |

## Before the portal closes

The OpenReview form closes at 05:00 UTC on 23 December, which is **Tuesday 22 December, 11:00 p.m. Central**.

1. **Dr. Namin agrees** to submit this paper with this author list.
2. **Every author has an OpenReview profile.** A profile with a university e-mail address is usually active quickly. Other addresses wait for manual approval, which can take days. Start here.
3. **Both of you read the paper**, Section 6 and "Use of Generative AI" in particular, and confirm the statements below.
4. **One of you can attend**, on 16 and 17 February 2027 in Montréal. Registration is $115, or $55 for students, until 10 January. Notification is on 10 January.
5. **Fill in the form** with the text below, upload `bridge-paper.pdf`, and tick the two required confirmations. One shares the authors' e-mail addresses with the program chairs. The other allows the paper and names to be made public if accepted.

The bridge is optional and non-archival: a talk or a poster. If you also plan to send this paper to NFM 2027 (abstract 4 January, paper 11 January), ask Dr. Namin how he reads its rule against work "published or submitted elsewhere": the bridge decision arrives one day before the NFM paper deadline.

## A note you could send Dr. Namin

A draft in your voice. Nothing has been sent.

> Dr. Namin, the Data2AgentEx bridge at AAAI-27 closes tonight (Tuesday), 11 p.m. Central. I have the trace-language paper in AAAI-27 format, 8 pages, attached. Section 6 is new: it studies our Kaggriculture entry, a farm game in which one program commands a farmer and hired hands. Please note what it says: the entry's core is another competitor's public agent, which we cite, and our network never ran in competition. Could you tell me by this afternoon whether you want to submit? If so, please read Section 6 and the statement on generative AI. We each need an OpenReview profile, and one of us would need to be in Montréal on 16 and 17 February.

## Statements only you and Dr. Namin can confirm

1. **"Use of Generative AI"** now reads:

   > At the authors' direction, an AI coding assistant (Claude Code, by Anthropic) drafted the text of this paper, wrote and ran the scripts of the case study, including its monitor and its seeded games, searched the development records for how the entry was built, and checked the paper against those records and the cited sources. The competition entry itself was assembled by LLM coding agents that the authors directed, among them Cursor's, around a public agent written by others (Section 6). The authors are responsible for the entire content of the paper.

   Cursor transcripts show its agent writing the land-purchase gate and running the training. Google's Antigravity probably wrote part of the layer too (its saved state names scratch files for the opening and the sales, but the conversation is gone). If it did, name it. OpenCode only read files that day, so it is not named. If another tool wrote parts of this paper or the earlier draft, add it.
2. **"LLM coding agents that we directed, mainly Cursor's, assembled it in one day."** If you wrote parts of the entry by hand, change this. No record covers 8:46 to 10:31 p.m., just before the upload.
3. **"We submitted it unchanged"** refers to submission 56555905, byte-identical to the public agent. Apache 2.0 allows the reuse with notices kept. I did not read the competition's rules on public code.
4. **"Our team's final standing ... was in the top quarter."** Rank 2,301 of 10,148.
5. **"We have not run it, and this paper makes no claim that depends on it."** The controlled experiment in Section 7.
6. **Nothing else is under review.** The other draft in Downloads carries an AAAI-27 line. If any version of it was submitted, settle that with Dr. Namin first.
7. **"The scripts and data are withheld during anonymous review."** The GitHub repository is public. See "Anonymity".
8. **The submitted `main.py` claims your copyright** over the whole file, including 7,374 lines written by others. Fix the header before you share the file with anyone.

## What the case study says now

- **Task and system:** a centrally controlled farm of up to 15 units, with a public rule-based core, your market layer, and a MuZero-style planner of 72,778 parameters.
- **How it was built:** decode, submit unchanged, two failed attempts to beat it locally (0–8 and 0–18), then the layer. The league script that was kept imports the file as a module, so it did not load it as Kaggle does.
- **R1:** the layer chose no unit operation; ladder ratings show no effect of it; head to head against the core it wins 92 of 100 seeded games.
- **R2:** the planner never ran; with it loaded the entry wins only 69 of the same 100.
- **Monitor:** a three-state DFA rejects all 15 competition traces (346 sales with no planner consultation).

Also changed: the abstract, contribution 4, the related work on multi-agent shields, "What the theory buys", "Threats to validity", the conclusion, and four new references. The theory sections are as before. `numbers.tex` is no longer used.

To go back to the NeuroGolf case study, use `previous/` for the PDF and `48f10e5` for the source. Its build notes are in `previous/build-notes-neurogolf.md`.

## Text for the OpenReview form

**Title**

A Trace-Language Theory of Agents: Goal-Driven Producers Guarded by Regular Verifiers

**Keywords**

trace languages; runtime verification; deterministic finite automata; LLM agents; multi-agent systems; tool-call guardrails; Chomsky hierarchy; executable checks; agent traces

**TL;DR** (214 characters; the limit is 250)

A DFA guard in an agent's retry loop guarantees prefix safety, sound outputs, bounded queries and O(1) per-symbol monitoring for any generator, but feeding rejections back means outputs need not lie in L(G) ∩ L(V).

**Abstract** (1,803 characters; the limit is 5,000)

Recent work asks whether LLM agents are “just automata” and maps agent memory architectures onto the Chomsky hierarchy. We ask the follow-on engineering question: when an unrestricted goal-driven agent (a generator G) is paired with a deliberately weak verifier V, what does the verifier's class guarantee about the composed system? We identify an agent with its trace language, the set of strings of effectful operations its accepting runs can emit, and study a guarded loop in which a deterministic finite automaton (DFA) admits or rejects each operation the agent proposes and reports each rejection back to it. Three results follow. First, the regular guard gives guarantees that do not depend on the generator's class: every committed prefix can still be extended to a trace the verifier accepts, every returned trace is accepted by the verifier, and monitoring costs O(1) per symbol. Second, the guard does not make membership in the post-filtered language L(G) ∩ L(V) decidable, even though each Chomsky class is closed under intersection with a regular language. Third, once rejections are fed back to the generator, the loop's output need not lie in L(G) ∩ L(V) at all; post-filtering and feedback are different compositions. We illustrate the framework on a multi-agent system, a program that played a farm-simulation competition by directing a farmer and up to 14 hired hands in a market shared with an opponent. Re-executing the submitted program on its recorded games shows that another competitor's public rule-based agent, used unchanged, chose every unit operation; that our learned planner was never loaded in competition; and that a three-state DFA over an instrumented trace detects the missing component. We state which parts of the case study are evidence and what it does not show.

## Anonymity

The PDF contains no names, affiliation, repository address, team name, exact rating or submission ID, and its metadata holds no date or author. A reviewer who searches could still find you:

- The GitHub repository and its Pages site are public and carry the paper's title.
- Your Kaggle notebook `kaggriculture-muzero-post-mortem` is public, names your team and describes the entry.

To be anonymous in practice, make them private until 10 January. That is your decision; nothing was changed.

## What was not checked

- The Antigravity conversation, the two hours before the upload, and how the file was uploaded.
- The competition's rules on reusing public code.
- The theory sections and earlier citations were not re-checked in this round; they did not change. Still open from before: the theorem numbers in Hopcroft and Ullman (1979), and the paywalled journal texts of Ligatti et al. (2005) and Bauer et al. (2011).
- The new case study has not had a separate reviewer pass.
- OpenReview profiles. I cannot create an account or submit for you.

## Rebuilding

```bash
cd latex
P='\pdfinfoomitdate=1 \pdfsuppressptexinfo=-1 \pdftrailerid{} \input{main}'
pdflatex "$P" && bibtex main && pdflatex "$P" && pdflatex "$P"
```

`case_numbers.tex` comes from `case-study/run.sh`, after `case-study/fetch.sh` has downloaded the submission and replays into the same empty folder.
