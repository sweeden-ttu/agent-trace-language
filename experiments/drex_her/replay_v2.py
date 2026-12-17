"""Replay a GGA-DM call log through the enhancer, monitor, HER relabeller and coach.

usage: python replay_v2.py drex_calls.jsonl drex_monitor.json [out_dir]
Writes enhanced_trace.csv, her_examples.jsonl, alphabet.json, coach_events.csv.
"""
import collections, csv, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alphabet, coach, enhance, her  # noqa: E402


def main(calls, monitor_json, out="."):
    os.makedirs(out, exist_ok=True)
    obs = enhance.obs_from_calls_jsonl(calls)
    by = collections.defaultdict(list)
    for o in obs:
        by[(o.seed, o.game)].append(o)
    base = lambda: alphabet.Alphabet.from_monitor_json(monitor_json)
    traces = {k: enhance.enhance_all(v, base())[k] for k, v in by.items()}
    macros = her.mine_macros(by, traces)
    rng = random.Random(0)
    rows, exs, cev = [], [], []
    for k, os_ in by.items():
        A = base()
        C = coach.Coach(A, coach.PromptBook(), game=k[1])
        C.offer_edits(macros)
        outs = her.outcomes_by_turn(traces[k])
        acts = []
        for o in os_:
            acts.append(o.chosen)
            C.observe(o.turn, sorted(outs[o.turn]), acts)
        cev += [(k[0], k[1], *e) for e in C.events]
        mon = alphabet.Monitor(A)
        verdict = mon.check([s for s, _, _ in traces[k]])
        print(k, "monitor:", verdict["accepted"], verdict["missing"], verdict["forbidden"],
              "| coach level", C.level, "T=%.2f" % C.k.temperature)
        rows += [(k[0], k[1], i, s, t, v) for i, (s, t, v) in enumerate(traces[k])]
        exs += her.relabel(os_, traces[k], intended="SCORE_UP", rng=rng)
    with open(os.path.join(out, "enhanced_trace.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["seed", "game", "position", "symbol", "turn", "alphabet_version"]); w.writerows(rows)
    with open(os.path.join(out, "her_examples.jsonl"), "w") as f:
        for e in exs:
            f.write(json.dumps(e.__dict__) + "\n")
    with open(os.path.join(out, "coach_events.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["seed", "game", "turn", "symbol", "what"]); w.writerows(cev)
    print(len(rows), "events,", len(exs), "HER examples,", len(macros), "macro proposals")


if __name__ == "__main__":
    main(*sys.argv[1:])
