"""Print retrieval accuracy: python -m tests.score"""
from hos.corpus import load
from hos.search import Index
from tests.holdout import HOLDOUT
from tests.questions import CASES


def score(cases, index):
    out = {}
    for k in (1, 3, 5):
        out[k] = sum(
            any(h.passage.citation.startswith(w) for h in index.search(q, k)) for q, w in cases
        )
    return out


if __name__ == "__main__":
    ix = Index(load())
    for name, cases in (("tuning set", CASES), ("holdout set", HOLDOUT)):
        s = score(cases, ix)
        print(f"{name}: {len(cases)} questions | right rule ranked 1st: {s[1]} | in top 3: {s[3]} | in top 5: {s[5]}")
