import unittest

from hos.answer import Assistant
from hos.corpus import load
from hos.search import Index
from tests.questions import CASES, NOT_COVERED

INDEX = Index(load())
BOT = Assistant(INDEX)


class CorpusTests(unittest.TestCase):
    def test_every_passage_has_citation_text_and_source(self):
        passages = load()
        self.assertGreater(len(passages), 50)
        for p in passages:
            self.assertTrue(p.citation.startswith("395."), p.citation)
            self.assertGreater(len(p.text), 40, p.citation)
            self.assertTrue(p.source.startswith("https://www.ecfr.gov/"), p.citation)


class RetrievalTests(unittest.TestCase):
    def test_top_result(self):
        misses = []
        for q, want in CASES:
            got = INDEX.search(q, k=1)[0].passage.citation
            if not got.startswith(want):  # str.startswith accepts a tuple
                misses.append(f"{q!r}: wanted {want}, got {got}")
        self.assertEqual(misses, [], "\n" + "\n".join(misses))

    def test_answers_cite_the_rule(self):
        for q, want in CASES:
            ans = BOT.ask(q, use_claude=False)
            self.assertTrue(ans.covered, q)
            wants = want if isinstance(want, tuple) else (want,)
            self.assertTrue(any(c.startswith(f"49 CFR § {w}") for c in ans.citations for w in wants), (q, ans.citations))
            self.assertTrue(ans.quotes, q)

    def test_quotes_are_verbatim(self):
        texts = {p.label: p.text for p in load()}
        for q, _ in CASES:
            for cite, sentence in BOT.ask(q, use_claude=False).quotes:
                self.assertIn(sentence, texts[cite])

    def test_says_when_not_covered(self):
        for q in NOT_COVERED:
            self.assertFalse(BOT.ask(q, use_claude=False).covered, q)


if __name__ == "__main__":
    unittest.main()
