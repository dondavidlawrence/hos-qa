"""Plain-Python BM25 search over the passages, tuned for how drivers phrase questions."""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .corpus import Passage

STOP = set(
    """a an and are as at be been but by can could do does did for from had has have how i if in
    into is it its may me might my no not of on or our shall should so than that the their them then
    there these they this to up was we what when where which while who why will with would you your
    am get got go going much many any some""".split()
)

# Driver shorthand -> the words the regulation actually uses.
EXPANSIONS: list[tuple[str, str]] = [
    (r"\b34\b|restart", "34 consecutive hours off duty restart"),
    (r"split|7/3|8/2|7 and 3|8 and 2", "sleeper berth split 7 consecutive hours 2 consecutive hours paired period"),
    (r"sleeper|bunk", "sleeper berth"),
    (r"short[- ]?haul|local driver|air[- ]?mile", "short-haul 150 air-mile radius normal work reporting location"),
    (r"\bbreak\b|30[- ]?min|half[- ]?hour", "30 consecutive minutes interruption 8 cumulative hours driving"),
    (r"\b14\b|window|clock|after (i )?(start|come on|clock in)", "14 hours after coming on duty period"),
    (r"\b11\b|drive (in|per) (a )?day|hours? (can|may) i drive|daily (driving|limit)|driving limit|how long can i drive", "11 hours driving time limit"),
    (r"\b10\b.*off|reset.*shift|start.*shift", "10 consecutive hours off duty"),
    (r"\b60\b|\b70\b|recap|weekly|cycle", "60 hours 7 consecutive days 70 hours 8 consecutive days on duty"),
    (r"weather|snow|ice|fog|traffic|accident|road closure", "adverse driving conditions"),
    (r"\b16\b", "16 consecutive hours after coming on duty released from duty normal work reporting location"),
    (r"logbook|\blogs?\b|paper log|duty status", "record of duty status"),
    (r"\beld\b|e-?log", "electronic logging device ELD record of duty status"),
    (r"\bkeep\b|retain|how long", "retain records period"),
    (r"out of service|\boos\b|roadside|inspector|dot officer", "ordered out of service criteria"),
    (r"pre[- ]?trip|post[- ]?trip|inspect", "inspecting servicing conditioning commercial motor vehicle"),
    (r"extra|extend|more time|additional", "additional 2 hours extend"),
    (r"paper", "manually record duty status instead of ELD"),
    (r"\bbus\b|passenger|motorcoach", "passenger-carrying"),
    (r"team|co-?driver|passenger seat|riding along", "passenger seat moving property-carrying vehicle team"),
    (r"deadhead|ride home|travel time", "travel time directed by the motor carrier"),
    (r"farm|harvest|crop|livestock", "agricultural commodities farm supplies planting harvesting"),
    (r"on[- ]?duty|loading|unloading|fuel|pre[- ]?trip|waiting", "on-duty time"),
    (r"false|fake|falsif|tamper", "false report tamper"),
    (r"old truck|older truck|pre-?2000|model year", "manufactured before model year 2000"),
    (r"new driver|first time|new job|second job|two companies|another carrier|new company|new carrier|starting at", "first time intermittently more than one motor carrier"),
]

TOKEN = re.compile(r"[a-z0-9]+(?:[-/][a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    out = []
    for tok in TOKEN.findall(text.lower()):
        for part in re.split(r"[-/]", tok) if not tok.replace("/", "").isdigit() else [tok]:
            if part and part not in STOP:
                out.append(_stem(part))
    return out


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def expand(query: str) -> str:
    q = query.lower()
    extra = [words for pattern, words in EXPANSIONS if re.search(pattern, q)]
    return " ".join([query, *extra])


@dataclass
class Hit:
    passage: Passage
    score: float


class Index:
    def __init__(self, passages: list[Passage], k1: float = 1.4, b: float = 0.6):
        self.passages = passages
        self.k1, self.b = k1, b
        # Topic labels count double: they say in plain words what the passage is about.
        self.docs = [tokenize(p.topic) * 2 + tokenize(p.text) + tokenize(p.citation) for p in passages]
        self.tf = [Counter(d) for d in self.docs]
        self.avgdl = sum(len(d) for d in self.docs) / max(len(self.docs), 1)
        df: Counter[str] = Counter()
        for d in self.docs:
            df.update(set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 3) -> list[Hit]:
        terms = tokenize(expand(query))
        # A definition (395.2) should win only when the question asks what something is or counts as.
        defining = re.search(r"what (is|are|does) (an? |the )?\w+( \w+)? (mean|count)|what counts|count(s)? as|considered|defin|meaning|is .* on[- ]duty", query.lower())
        cite = re.search(r"395\.\d+(?:\([a-z0-9]+\))*", query.lower())
        hits = []
        for p, tf, doc in zip(self.passages, self.tf, self.docs):
            score = 0.0
            for t in set(terms):
                f = tf.get(t)
                if f:
                    w = terms.count(t)
                    norm = f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(doc) / self.avgdl))
                    score += self.idf[t] * norm * (1 + 0.3 * (w - 1))
            if p.citation.startswith("395.2 "):
                score *= 1.25 if defining else 0.75
            if cite and p.citation.startswith(cite.group(0)):
                score += 25.0
            hits.append(Hit(p, score))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]
