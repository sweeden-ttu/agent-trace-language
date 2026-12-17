"""Versioned, trainer-editable event alphabet and a rebuildable keyword monitor.

The base alphabet is the one in ``drex_monitor.json`` (gga-dm-trace-monitor-1).
A trainer (the second LLM) may *extend* it while the agent is playing:

* ``outcome`` symbols: predicates over an observation record (score went up,
  screen is new, life lost, ...). The enhancer emits them after each action.
* ``macro`` symbols: a named, fixed sequence of base actions. They are added to
  the agent's option list, so the trainer can change what the agent can say.
* ``goal`` symbols: GOAL_SET:<name> / GOAL_HIT:<name>, used by HER.
* ``derived`` symbols: a sequence pattern over existing symbols; emitted when
  the pattern completes (a finite-state transducer step, so regularity holds).

Edits are monotone with respect to safety: the trainer may add symbols and add
required/forbidden keywords, but may not delete or rename a base symbol, nor
remove or weaken a forbidden keyword. Every edit bumps the version, and every
trace row records the version it was emitted under. Monitor rebuild is an
Aho-Corasick construction over the keyword set, linear in total keyword length.
"""
from __future__ import annotations

import json
import re
from collections import deque
from dataclasses import dataclass, field, asdict
from typing import Callable

BASE_SYMBOLS = [
    "GAME_START", "GAME_END", "GAME_ABORT", "QUESTION", "CALL", "CALL_ERR",
    "REPLY_OK", "REPLY_BAD", "LATE", "PICK_TOP", "PICK_SAMPLED", "SKIP",
    "ACT_WAIT", "ACT_HOLD", "ACT_TAP", "ACT_CLICK", "ACT_FIRE", "ACT_DRAG",
    "ACT_MACRO", "ACCEPTED", "REFUSED", "REFUSED_RUN", "AFTER_END",
]

# Outcome symbols proposed for v2. They need no trainer: the enhancer derives them.
DEFAULT_OUTCOMES = [
    "SCREEN_NEW",      # first visit to this screen hash
    "SCREEN_REVISIT",  # screen seen before
    "NO_CHANGE",       # screen did not change after the action
    "STUCK",           # NO_CHANGE for >= stuck_k consecutive turns
    "LOOP",            # same action chosen >= loop_k times in a row
    "SCORE_UP", "SCORE_DOWN", "LIFE_LOST", "LEVEL_UP", "MENU",
    "GAME_OVER",
]

NAME_RE = re.compile(r"^[A-Z][A-Z0-9_:]{1,47}$")


class AlphabetEditRefused(ValueError):
    pass


@dataclass
class SymbolDef:
    name: str
    kind: str                      # base | outcome | macro | goal | derived
    definition: object = None      # macro: list[str] of option labels;
                                   # derived: list[str] symbol pattern;
                                   # outcome: name of a predicate in PREDICATES
    author: str = "base"
    version_added: int = 0
    note: str = ""


@dataclass
class Keyword:
    symbols: list[str]
    kind: str                      # required | forbidden
    category: str
    author: str = "base"


@dataclass
class Alphabet:
    version: int = 1
    symbols: dict[str, SymbolDef] = field(default_factory=dict)
    keywords: list[Keyword] = field(default_factory=list)
    max_macros: int = 16
    log: list[dict] = field(default_factory=list)

    # ---------- construction ----------
    @classmethod
    def from_monitor_json(cls, path: str, with_outcomes: bool = True) -> "Alphabet":
        cfg = json.load(open(path))
        a = cls()
        for s in cfg["alphabet"]:
            a.symbols[s] = SymbolDef(s, "base")
        for k in cfg["keywords"]:
            a.keywords.append(Keyword(list(k["symbols"]), k["kind"], k["category_or_name"]))
        if with_outcomes:
            for s in DEFAULT_OUTCOMES:
                a.symbols[s] = SymbolDef(s, "outcome", definition=s.lower(), author="enhancer", version_added=1)
        return a

    # ---------- trainer-facing edit API (the only way to change the alphabet) ----------
    def propose(self, edit: dict, author: str = "trainer") -> int:
        """Apply one edit from the trainer. Returns the new version or raises.

        edit = {"op": "add_symbol", "name": ..., "kind": "macro"|"outcome"|"goal"|"derived",
                "definition": ..., "note": ...}
             | {"op": "add_keyword", "symbols": [...], "kind": "required"|"forbidden", "category": ...}
             | {"op": "retire_symbol", "name": ...}   # trainer-added symbols only
        """
        op = edit.get("op")
        if op == "add_symbol":
            name, kind = edit["name"], edit["kind"]
            if not NAME_RE.match(name):
                raise AlphabetEditRefused(f"bad symbol name {name!r}")
            if name in self.symbols:
                raise AlphabetEditRefused(f"{name} already exists")
            if kind not in ("macro", "outcome", "goal", "derived"):
                raise AlphabetEditRefused(f"trainer cannot add kind {kind!r}")
            if kind == "macro":
                n_macros = sum(1 for s in self.symbols.values() if s.kind == "macro" and s.author != "retired")
                if n_macros >= self.max_macros:
                    raise AlphabetEditRefused("macro budget exhausted")
                steps = edit["definition"]
                if not (isinstance(steps, list) and 1 <= len(steps) <= 8):
                    raise AlphabetEditRefused("macro must be 1..8 option labels")
            if kind == "derived":
                pat = edit["definition"]
                unknown = [p for p in pat if p not in self.symbols]
                if unknown:
                    raise AlphabetEditRefused(f"derived pattern uses unknown symbols {unknown}")
            self.symbols[name] = SymbolDef(name, kind, edit.get("definition"), author,
                                           self.version + 1, edit.get("note", ""))
        elif op == "add_keyword":
            syms = edit["symbols"]
            unknown = [s for s in syms if s not in self.symbols]
            if unknown:
                raise AlphabetEditRefused(f"keyword uses unknown symbols {unknown}")
            if edit["kind"] not in ("required", "forbidden"):
                raise AlphabetEditRefused("keyword kind must be required|forbidden")
            self.keywords.append(Keyword(list(syms), edit["kind"], edit.get("category", "+".join(syms)), author))
        elif op == "retire_symbol":
            s = self.symbols.get(edit["name"])
            if s is None or s.author in ("base", "enhancer"):
                raise AlphabetEditRefused("only trainer-added symbols can be retired")
            if any(edit["name"] in k.symbols and k.kind == "forbidden" for k in self.keywords):
                raise AlphabetEditRefused("symbol is part of a forbidden keyword")
            s.author = "retired"       # kept for old traces; no longer emitted or offered
        else:
            raise AlphabetEditRefused(f"unknown op {op!r}")
        self.version += 1
        self.log.append({"version": self.version, "author": author, "edit": edit})
        return self.version

    def macros(self) -> dict[str, list[str]]:
        return {s.name: s.definition for s in self.symbols.values()
                if s.kind == "macro" and s.author != "retired"}

    def derived(self) -> dict[str, list[str]]:
        return {s.name: s.definition for s in self.symbols.values()
                if s.kind == "derived" and s.author != "retired"}

    def to_json(self) -> str:
        return json.dumps({"version": self.version,
                           "symbols": [asdict(s) for s in self.symbols.values()],
                           "keywords": [asdict(k) for k in self.keywords],
                           "log": self.log}, indent=1)


# ---------------- Aho-Corasick keyword monitor over symbol sequences ----------------
class Monitor:
    """Accept a completed trace iff every required category matched and no forbidden
    keyword matched (same policy as gga-dm-trace-monitor-1), over the *current*
    alphabet. ``rebuild`` is called after each alphabet edit."""

    def __init__(self, alphabet: Alphabet):
        self.rebuild(alphabet)

    def rebuild(self, alphabet: Alphabet) -> None:
        self.version = alphabet.version
        self.keywords = list(alphabet.keywords)
        self.goto: list[dict[str, int]] = [{}]
        self.out: list[list[int]] = [[]]
        for i, kw in enumerate(self.keywords):
            s = 0
            for sym in kw.symbols:
                if sym not in self.goto[s]:
                    self.goto.append({}); self.out.append([])
                    self.goto[s][sym] = len(self.goto) - 1
                s = self.goto[s][sym]
            self.out[s].append(i)
        self.fail = [0] * len(self.goto)
        q = deque(self.goto[0].values())
        while q:
            r = q.popleft()
            for sym, u in self.goto[r].items():
                q.append(u)
                f = self.fail[r]
                while f and sym not in self.goto[f]:
                    f = self.fail[f]
                self.fail[u] = self.goto[f].get(sym, 0) if self.goto[f].get(sym, 0) != u else 0
                self.out[u] = self.out[u] + self.out[self.fail[u]]
        self.required = {k.category for k in self.keywords if k.kind == "required"}

    @property
    def n_states(self) -> int:
        return len(self.goto)

    def check(self, trace: list[str]) -> dict:
        s, hits = 0, []
        for sym in trace:
            while s and sym not in self.goto[s]:
                s = self.fail[s]
            s = self.goto[s].get(sym, 0)
            hits.extend(self.out[s])
        cats = {self.keywords[i].category for i in hits if self.keywords[i].kind == "required"}
        forb = sorted({self.keywords[i].category for i in hits if self.keywords[i].kind == "forbidden"})
        missing = sorted(self.required - cats)
        return {"accepted": not missing and not forb, "missing": missing,
                "forbidden": forb, "matches": len(hits), "alphabet_version": self.version}
