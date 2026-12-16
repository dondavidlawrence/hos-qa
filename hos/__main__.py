"""Command line: python -m hos "Can I drive after 14 hours?"  |  python -m hos  (interactive)  |  python -m hos --serve"""
from __future__ import annotations

import argparse
import sys

from .answer import Assistant, render


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="hos", description="Hours-of-service Q&A with citations to 49 CFR Part 395.")
    ap.add_argument("question", nargs="*", help="your question (leave empty for interactive mode)")
    ap.add_argument("--offline", action="store_true", help="quote the rule text only; never call Claude")
    ap.add_argument("--serve", action="store_true", help="start a local web page on http://127.0.0.1:8000")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args(argv)

    if args.serve:
        from .web import serve
        serve(args.port, use_claude=not args.offline)
        return 0

    bot = Assistant()
    if args.question:
        print(render(bot.ask(" ".join(args.question), use_claude=not args.offline)))
        return 0
    print("Ask an hours-of-service question (blank line to quit).")
    for line in sys.stdin:
        q = line.strip()
        if not q:
            break
        print(render(bot.ask(q, use_claude=not args.offline)), end="\n\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
