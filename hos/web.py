"""A one-page local web UI using only the Python standard library."""
from __future__ import annotations

import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .answer import DISCLAIMER, Assistant

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>HOS Q&amp;A</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;color:#1b2533;line-height:1.5}}
h1{{font-size:1.4rem;margin-bottom:.2rem}} .sub{{color:#5b6675;margin-top:0}}
form{{display:flex;gap:.5rem;margin:1.2rem 0}} input{{flex:1;padding:.6rem;font-size:1rem;border:1px solid #b8c2cf;border-radius:6px}}
button{{padding:.6rem 1rem;font-size:1rem;background:#1f3a5f;color:#fff;border:0;border-radius:6px;cursor:pointer}}
.ans{{background:#f4f6f9;border-left:4px solid #1f3a5f;padding:1rem;border-radius:4px;white-space:pre-wrap}}
.quote{{margin:.6rem 0}} .cite{{font-weight:600}} .note{{font-size:.85rem;color:#5b6675;margin-top:1.5rem}}
.ex a{{display:inline-block;margin:.2rem .4rem .2rem 0;font-size:.9rem}}
</style></head><body>
<h1>Hours-of-service Q&amp;A</h1><p class="sub">Answers from the text of 49 CFR Part 395, with the rule cited.</p>
<form method="get"><input name="q" value="{q}" placeholder="e.g. When do I need a 30-minute break?" autofocus><button>Ask</button></form>
<div class="ex">{examples}</div>
{answer}
<p class="note">{disclaimer}</p></body></html>"""

EXAMPLES = [
    "How many hours can I drive in a day?",
    "When do I need a 30-minute break?",
    "How does the 34-hour restart work?",
    "Can I split my sleeper berth time?",
    "How long do I have to keep my logs?",
]


def _answer_html(ans) -> str:
    if ans.mode == "claude":
        body = f'<div class="ans">{html.escape(ans.text)}</div>'
    else:
        body = ""
    quotes = "".join(
        f'<div class="quote"><span class="cite">{html.escape(c)}</span><br>&ldquo;{html.escape(s)}&rdquo;</div>'
        for c, s in ans.quotes
    )
    if not ans.covered:
        return f'<div class="ans">{html.escape(ans.text)}</div>'
    return body + (f'<div class="ans">{quotes}</div>' if quotes else "")


def serve(port: int = 8000, use_claude: bool = True) -> None:
    bot = Assistant()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            url = urlparse(self.path)
            if url.path != "/":
                self.send_error(404)
                return
            q = parse_qs(url.query).get("q", [""])[0].strip()[:300]
            answer = _answer_html(bot.ask(q, use_claude=use_claude)) if q else ""
            examples = "".join(f'<a href="/?q={html.escape(e)}">{html.escape(e)}</a>' for e in EXAMPLES)
            body = PAGE.format(q=html.escape(q), examples=examples, answer=answer, disclaimer=html.escape(DISCLAIMER))
            data = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    print(f"HOS Q&A running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
