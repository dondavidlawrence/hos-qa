"""Turn search hits into a cited answer.

Default mode is offline and free: it quotes the most relevant sentences of the
regulation, each with its citation. If the `anthropic` package is installed and
HOS_MODEL plus API credentials are set, a Claude model writes a short
plain-English answer that may only use the quoted passages.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .search import Hit, Index, tokenize, expand

DISCLAIMER = (
    "Study aid only, not legal advice. Check the current rule at ecfr.gov and your "
    "carrier's policy; state rules and FMCSA guidance can add to or change these limits."
)
MIN_SCORE = 6.0  # below this, the corpus probably does not cover the question


@dataclass
class Answer:
    question: str
    text: str
    citations: list[str] = field(default_factory=list)
    quotes: list[tuple[str, str]] = field(default_factory=list)  # (citation, sentence)
    mode: str = "offline"
    covered: bool = True


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.;:])\s+(?=\(?[A-Z0-9(])", text)
    out = []
    for p in (p.strip() for p in parts):
        if len(p) <= 25:
            continue
        if "—" in p and len(p.split("—")[-1]) < 40:  # a bare heading like "(i) Driving time."
            continue
        out.append(p)
    return out


def _best_sentences(hit: Hit, query_terms: set[str], n: int = 2) -> list[str]:
    scored = []
    for i, s in enumerate(_sentences(hit.passage.text)):
        overlap = len(query_terms & set(tokenize(s)))
        scored.append((overlap, -i, s))
    scored.sort(reverse=True)
    best = [s for overlap, _, s in scored[:n] if overlap > 0]
    # keep regulation order
    order = {s: i for i, s in enumerate(_sentences(hit.passage.text))}
    return sorted(best, key=order.get)


def offline_answer(question: str, hits: list[Hit]) -> Answer:
    if not hits or hits[0].score < MIN_SCORE:
        return Answer(
            question,
            "I couldn't find this in the text of 49 CFR Part 395 that this tool carries. "
            "It may be covered by FMCSA guidance or another part of the rules, so check "
            "fmcsa.dot.gov or ask your safety department.",
            covered=False,
        )
    terms = set(tokenize(expand(question)))
    lines, quotes, cites = [], [], []
    for hit in hits:
        if hit is not hits[0] and hit.score < hits[0].score * 0.7:
            continue
        p = hit.passage
        sents = _best_sentences(hit, terms)
        if not sents:
            continue
        cites.append(p.label)
        lines.append(f"{p.label} ({p.topic}):")
        for s in sents:
            quotes.append((p.label, s))
            lines.append(f'  "{s}"')
    return Answer(question, "\n".join(lines), cites, quotes)


SYSTEM = """You answer U.S. hours-of-service questions for truck and bus driver trainees.
Use only the regulation passages given in the user's message. Answer in 2 to 5 plain sentences,
and put the citation (for example "49 CFR § 395.3(a)(2)") after each sentence that relies on it.
If the passages don't answer the question, say so and suggest checking FMCSA guidance.
Do not add numbers, exceptions or rules that are not in the passages."""


def claude_answer(question: str, hits: list[Hit]) -> Answer | None:
    model = os.environ.get("HOS_MODEL")
    if not model:
        return None
    try:
        import anthropic
    except ImportError:
        return None
    context = "\n\n".join(f"[{h.passage.label}] {h.passage.topic}\n{h.passage.text}" for h in hits)
    try:
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=model,
            max_tokens=1024,
            system=SYSTEM,
            messages=[{"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
        )
    except TypeError:  # no API key or `ant auth login` profile found
        _note("Claude mode skipped: no Anthropic credentials found. Showing the rule text only.")
        return None
    except anthropic.APIStatusError as err:
        _note(f"Claude mode skipped: the API returned {err.status_code}. Showing the rule text only.")
        return None
    except anthropic.APIConnectionError:
        _note("Claude mode skipped: couldn't reach the API. Showing the rule text only.")
        return None
    if msg.stop_reason == "refusal":
        _note("Claude mode declined this question. Showing the rule text only.")
        return None
    text = "".join(b.text for b in msg.content if b.type == "text").strip()
    if not text:
        return None
    return Answer(question, text, [h.passage.label for h in hits], mode="claude")


def _note(text: str) -> None:
    import sys
    print(text, file=sys.stderr)


class Assistant:
    def __init__(self, index: Index | None = None):
        if index is None:
            from .corpus import load
            index = Index(load())
        self.index = index

    def ask(self, question: str, use_claude: bool = True) -> Answer:
        hits = self.index.search(question, k=5)
        offline = offline_answer(question, hits[:3])
        if use_claude and offline.covered:
            # Claude sees the top 5 passages, so it can pick the right rule when keyword ranking is off.
            generated = claude_answer(question, hits)
            if generated:
                generated.quotes = offline.quotes
                return generated
        return offline


def render(ans: Answer) -> str:
    out = [ans.text]
    if ans.mode == "claude" and ans.quotes:
        out.append("\nRule text:")
        out += [f'  {c}: "{s}"' for c, s in ans.quotes]
    out.append(f"\n{DISCLAIMER}")
    return "\n".join(out)
