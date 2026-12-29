# Hours-of-Service Q&A

**[Try the demo](https://donalddlawrence.com/hos-demo.html)** — Ask an hours-of-service question and see the cited rule text; study aid, not legal advice.

![Hours-of-Service Q&A demo screenshot: 30-minute break query retrieves 49 CFR 395.3(a)(3)(ii) and links to the current eCFR.](docs/live-demo-screenshot-2026-12-22.jpg)

*Live demo screenshot: educational retrieval from the dated corpus, not legal or compliance advice.*

Ask an hours-of-service question in plain words and get back the exact federal rule that answers it, with the citation.

```
$ python -m hos "When do I need a 30-minute break?"
49 CFR § 395.3(a)(3)(ii) (Interruption of driving time: 30-minute break after 8 hours of driving):
  "Except for drivers who qualify for either of the short-haul exceptions in § 395.1(e)(1) or (2),
   driving is not permitted if more than 8 hours of driving time have passed without at least a
   consecutive 30-minute interruption in driving status."
  "A consecutive 30-minute interruption of driving status may be satisfied either by off-duty,
   sleeper berth or on-duty not driving time or by a combination of off-duty, sleeper berth and
   on-duty not driving time."
```

> **Study aid, not legal advice.** This tool quotes the federal rule text only. FMCSA guidance, state rules, waivers and your carrier's own policy can add to or change what applies to you. Always check the current rule at [ecfr.gov](https://www.ecfr.gov/current/title-49/subtitle-B/chapter-III/subchapter-B/part-395) and ask your safety department.

## Why I built it

New drivers learn the hours-of-service rules from slides and summaries, and the questions they actually ask ("does fueling count as on duty?", "how does the split sleeper work?") rarely match the slide. The answer is always in 49 CFR Part 395, but the regulation is long and hard to search. This demo shows a simple, auditable way to put applied AI in front of trainees: every answer is tied to the rule text it came from, so a trainer can check it in seconds.

## How it works

1. **Rule text (`corpus/`).** Sections 395.1, 395.2, 395.3, 395.5, 395.8 and 395.13, copied verbatim from the eCFR (title 49 current as of December 14, 2026) and split into 58 passages, each with its paragraph citation and a short plain-English topic.
2. **Search (`hos/search.py`).** A small BM25 keyword search written in plain Python. It translates driver shorthand into the regulation's wording first ("34 restart" becomes "34 or more consecutive hours off duty", "bad weather" becomes "adverse driving conditions"), and it favors a definition only when the question asks what something means or counts as.
3. **Answer (`hos/answer.py`).**
   - **Offline mode (default, free):** quotes the most relevant sentences from the top passages, each with its citation. Every quote is checked by the tests to be word for word from the rule.
   - **Claude mode (optional):** if the `anthropic` package is installed and `HOS_MODEL` and API credentials are set, a Claude model reads the top 5 passages and writes a 2 to 5 sentence answer, citing a paragraph after each sentence and using nothing outside the passages. The quoted rule text is shown under its answer.
   - If nothing scores well enough, the tool says the rule text it carries doesn't cover the question instead of guessing (for example, personal conveyance is FMCSA guidance, not regulation text).

## Run it

Python 3.10 or later. No packages are needed for the offline mode.

```bash
python -m hos "Can I split my sleeper berth 7 and 3?"   # one question
python -m hos                                           # ask several, blank line to quit
python -m hos --serve                                   # web page at http://127.0.0.1:8000
```

Claude mode (optional, uses your Anthropic API account):

```bash
pip install anthropic
ant auth login            # or set ANTHROPIC_API_KEY
export HOS_MODEL=<a current Claude model id from Anthropic's models page>
python -m hos "Does deadhead time count as on duty?"
```

Add `--offline` to any command to skip Claude.

## How well it works

```bash
python -m unittest -v tests.test_hos   # checks citations, verbatim quotes, "not covered" answers
python -m tests.score                  # retrieval accuracy
```

| Question set | Questions | Right rule ranked 1st | In top 3 | In top 5 |
|---|---|---|---|---|
| Tuning set (`tests/questions.py`, used to tune the search) | 28 | 28 | 28 | 28 |
| Holdout set (`tests/holdout.py`, written afterwards, never tuned on) | 12 | 5 | 8 | 9 |

The holdout numbers are the honest ones: keyword search handles the common phrasings well and misses when a question uses words the rule doesn't (for example "behind the wheel" or "13 hours"). That is why Claude mode reads the top 5 passages rather than only the first. The next improvement would be adding embedding search alongside BM25.

## What's not in it

- FMCSA guidance and FAQs (personal conveyance, yard moves), the ELD technical rules in Subpart B, and state rules.
- Any carrier's data or policy. Everything here is public federal regulation text.

## Updating the rule text

Each file in `corpus/` starts with the eCFR source address and the date it was copied. To refresh, copy the current text from those pages, keep the `@@ citation | topic` lines, and rerun the tests.

## Ownership and permissions

Project by Donald Lawrence. © 2026 Donald Lawrence, to the extent protected by applicable law. All rights reserved except as expressly licensed or otherwise permitted by law. Publicly available for portfolio review and exploration; sharing a link is welcome. There is no general license to reproduce, redistribute or commercialize protectable original material. Existing licenses, third-party terms, GitHub's terms and lawful uses remain unaffected. For reuse permissions or a commercial pilot, see [portfolio ownership and permissions](https://donalddlawrence.com/permissions.html).
