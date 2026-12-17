"""Live learners fed by HER examples. Two speeds:

Tier A, in game, every turn (microseconds, no GPU): ``OptionBias`` keeps a
logit bias per (game, screen key, option) learned from hindsight examples and is
added to Drex's log-probabilities before sampling. This is what can change
behaviour inside one 30 s game (25-38 decisions in v2).

Tier B, between games or on a background thread: ``LoRAReranker`` fine-tunes a
LoRA adapter on a second (small) model that re-scores Drex's top-K options for
a goal-conditioned prompt. Its scores are mixed with Drex's as a product of
experts, so Drex stays frozen and a bad adapter can be switched off (beta=0).
The same loss can instead train a LoRA on Drex itself once its scoring forward
is wired into ``score_options``.

Tier B is UNTESTED here: it needs a GPU, transformers+peft and model weights.

The trainer LLM can also edit the event alphabet (alphabet.Alphabet.propose);
``TRAINER_EDIT_PROMPT`` is the instruction it gets, and every edit it returns
passes through the monotone guard in alphabet.py.
"""
from __future__ import annotations

import math
import threading
from collections import defaultdict

import numpy as np


class OptionBias:
    def __init__(self, lr: float = 0.5, decay: float = 0.98, beta: float = 1.0, clip: float = 3.0):
        self.b = defaultdict(float)
        self.lr, self.decay, self.beta, self.clip = lr, decay, beta, clip

    def update(self, game: str, screen_key: str, option: str, weight: float):
        k = (game, screen_key, option)
        self.b[k] = float(np.clip(self.b[k] * self.decay + self.lr * weight, -self.clip, self.clip))

    def apply(self, game: str, screen_key: str, labels: list[str], probs: np.ndarray) -> np.ndarray:
        bias = np.array([self.b.get((game, screen_key, l), 0.0) for l in labels])
        logit = np.log(np.clip(probs, 1e-9, 1)) + self.beta * bias
        p = np.exp(logit - logit.max())
        return p / p.sum()


def mix(p_drex: np.ndarray, p_her: np.ndarray, beta: float) -> np.ndarray:
    """Product of experts over the same option list."""
    logit = (1 - beta) * np.log(np.clip(p_drex, 1e-9, 1)) + beta * np.log(np.clip(p_her, 1e-9, 1))
    p = np.exp(logit - logit.max())
    return p / p.sum()


class LoRAReranker:
    """Second-model reranker over Drex's top-K options (UNTESTED sketch).

    model_id: any local causal LM / VLM in the Kaggle input (internet is off).
    Scores option j as mean log-likelihood of its label text after the prompt.
    """

    def __init__(self, model_id: str, k: int = 16, rank: int = 16, lr: float = 1e-4,
                 device: str = "cuda"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from peft import LoraConfig, get_peft_model
        self.torch, self.k, self.device = torch, k, device
        self.tok = AutoTokenizer.from_pretrained(model_id)
        base = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16).to(device)
        cfg = LoraConfig(r=rank, lora_alpha=2 * rank, lora_dropout=0.05,
                         target_modules="all-linear", task_type="CAUSAL_LM")
        self.model = get_peft_model(base, cfg)
        self.opt = torch.optim.AdamW([p for p in self.model.parameters() if p.requires_grad], lr=lr)
        self.lock = threading.Lock()
        self.version = 0

    def _option_logp(self, prompt: str, options: list[str]):
        torch = self.torch
        enc_p = self.tok(prompt, return_tensors="pt").input_ids.to(self.device)
        scores = []
        for opt in options:
            enc_o = self.tok(" " + opt, return_tensors="pt", add_special_tokens=False).input_ids.to(self.device)
            ids = torch.cat([enc_p, enc_o], dim=1)
            logits = self.model(ids).logits[:, enc_p.shape[1] - 1:-1]
            lp = torch.log_softmax(logits.float(), -1).gather(-1, enc_o.unsqueeze(-1)).mean()
            scores.append(lp)
        return torch.stack(scores)

    def probs(self, prompt: str, options: list[str]) -> np.ndarray:
        with self.lock, self.torch.no_grad():
            s = self._option_logp(prompt, options)
        return self.torch.softmax(s, 0).cpu().numpy()

    def train_step(self, batch) -> float:
        """batch: list of (prompt, candidate options incl. target, target, weight).
        weight > 0: cross-entropy towards target; weight < 0: unlikelihood -log(1-p)."""
        torch = self.torch
        with self.lock:
            self.model.train()
            loss = 0.0
            for prompt, opts, target, w in batch:
                logp = torch.log_softmax(self._option_logp(prompt, opts), 0)
                j = opts.index(target)
                if w >= 0:
                    loss = loss - w * logp[j]
                else:
                    loss = loss + (-w) * -torch.log1p(-logp[j].exp().clamp(max=1 - 1e-6))
            loss = loss / max(1, len(batch))
            self.opt.zero_grad(); loss.backward(); self.opt.step()
            self.model.eval(); self.version += 1
        return float(loss)


def candidates(drex_top: list, target: str, k: int) -> list[str]:
    opts = [l for l, _p in drex_top[:k]]
    if target not in opts:
        opts[-1] = target
    return opts


TRAINER_EDIT_PROMPT = """You maintain the event alphabet of a game-playing agent.
Below are: the current alphabet (symbols with kinds), the enhanced event trace of the
last game (one symbol per line, with turn numbers), and macro candidates mined from
action n-grams that preceded progress.

Return a JSON list of at most 3 edits. Allowed ops:
  {"op":"add_symbol","name":"MACRO_...","kind":"macro","definition":[<1-8 existing option labels>],"note":"why"}
  {"op":"add_symbol","name":"...","kind":"derived","definition":[<existing symbols>],"note":"why"}
  {"op":"add_symbol","name":"GOAL:...","kind":"goal","definition":"<plain-language goal>","note":"why"}
  {"op":"add_keyword","symbols":[...],"kind":"required"|"forbidden","category":"..."}
  {"op":"retire_symbol","name":"<a symbol you added earlier>"}
You cannot delete base symbols or remove forbidden keywords. Prefer edits that
(a) give the agent a short macro for something it needed several tries to do, or
(b) name a failure pattern (e.g. STUCK then LOOP) so it can be forbidden or detected.
Return [] if nothing is worth changing.
"""
