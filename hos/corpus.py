"""Load the regulation text in corpus/ into citable passages."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

CORPUS_DIR = Path(__file__).resolve().parent.parent / "corpus"


@dataclass(frozen=True)
class Passage:
    citation: str  # e.g. "395.3(a)(2)"
    topic: str     # short plain-English label
    text: str      # verbatim regulation text
    source: str    # eCFR URL for the section
    as_of: str

    @property
    def label(self) -> str:
        return f"49 CFR § {self.citation}"


def _section_key(path: Path) -> tuple[int, ...]:
    return tuple(int(p) for p in re.findall(r"\d+", path.stem))


def load(corpus_dir: Path = CORPUS_DIR) -> list[Passage]:
    passages: list[Passage] = []
    for path in sorted(corpus_dir.glob("*.txt"), key=_section_key):
        source = as_of = ""
        cite = topic = None
        body: list[str] = []

        def flush() -> None:
            if cite is not None:
                passages.append(Passage(cite, topic or "", " ".join(body).strip(), source, as_of))

        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#SOURCE"):
                source = line.split(None, 1)[1].strip()
            elif line.startswith("#ASOF"):
                as_of = line.split(None, 1)[1].strip()
            elif line.startswith("#"):
                continue
            elif line.startswith("@@ "):
                flush()
                head = line[3:]
                cite, _, topic = (part.strip() for part in head.partition("|"))
                body = []
            elif line.strip():
                body.append(line.strip())
        flush()
    return passages
