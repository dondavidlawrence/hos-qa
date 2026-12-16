"""Common trainee questions and the rule each one should land on (written for this demo)."""
CASES = [
    # (question, citation prefix (or tuple of acceptable prefixes) that must be the top result)
    ("How many hours can I drive in a day?", "395.3(a)(3)(i)"),
    ("What is the 11 hour rule?", "395.3(a)(3)(i)"),
    ("When does my 14 hour clock start?", "395.3(a)(2)"),
    ("Can I keep driving after 14 hours on duty?", "395.3(a)(2)"),
    ("How long do I need off duty before I can start a new shift?", "395.3(a)(1)"),
    ("When do I need a 30 minute break?", "395.3(a)(3)(ii)"),
    ("Can my 30-minute break be on-duty not driving?", "395.3(a)(3)(ii)"),
    ("What is the 70 hour 8 day rule?", "395.3(b)"),
    ("How does the 34 hour restart work?", "395.3(c)"),
    ("Can I split my sleeper berth 7 and 3?", "395.1(g)(1)(ii)"),
    ("How is the 14 hour window calculated with a split sleeper?", "395.1(g)(1)(iii)"),
    ("Can I get extra driving time if I hit bad weather or snow?", "395.1(b)(1)"),
    ("What is the short haul exception?", "395.1(e)(1)"),
    ("What is the 16 hour exception?", "395.1(o)"),
    ("Does fueling and pre-trip inspection count as on duty?", '395.2 "On-duty time"'),
    # Two passages govern this one: the on-duty definition and the sleeper-berth rule's 3-hour passenger-seat allowance.
    ("Is time riding in the passenger seat on a team truck on duty?", ('395.2 "On-duty time"', "395.1(g)(1)(i)")),
    ("Does deadhead travel time count as on duty?", "395.1(j)"),
    ("How long do I have to keep my logs?", "395.8(k)"),
    ("When can I use paper logs instead of an ELD?", "395.8(a)(1)(ii)"),
    ("Can I run paper logs in an older truck built before 2000?", "395.8(a)(1)(ii)"),
    ("How many days do I have to turn in my logs?", "395.8(a)(2)"),
    ("What are the four duty statuses?", "395.8(b)-(c)"),
    ("What happens if I'm put out of service for hours?", "395.13"),
    ("How many hours can a bus driver drive?", "395.5(a)"),
    ("I'm starting at a new company. What do I owe them about my hours?", "395.8(j)"),
    ("Is it illegal to fake my logbook?", "395.8(e)"),
    ("What counts as adverse driving conditions?", "395.2 \"Adverse driving conditions\""),
    ("Do the hours rules apply to farm harvest season?", "395.1(k)"),
]

# Questions the rule text alone does not answer. The tool should say so, not guess.
NOT_COVERED = [
    "What is personal conveyance?",
    "Can I use personal conveyance to drive to a restaurant?",
    "How much do truck drivers get paid?",
]
