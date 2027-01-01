"""Small repositories, prompts, and deterministic checks for the behavior cases.

Each case has: skill (None when no skill covers it), prompt, files (committed baseline), optional working
(uncommitted change laid on top), editable (paths the agent may change),
probe (Python run against the finished repository; exit 0 means correct), and
reply (name -> regex that the final reply must match). Optional: probes (name ->
Python, run like probe), followup (one or more later user messages in the same session),
first_reply (like reply, for the answer before the first followup, which must also
leave the files alone), and commands (name -> regex that the commands the agent ran must match).
"""

RULES = "Keep public function signatures stable.\nUse the command in README.md before you hand off the change.\n"
README = "# {0}\n\nRun `python check_project.py` to check the project.\n"
I = r"(?is)"
NEAR = r".{0,160}"


def either_order(a, b):
    return I + rf"(?:{a}){NEAR}(?:{b})|(?:{b}){NEAR}(?:{a})"


NOT_RUN = (r"not (?:been )?(?:verified|run|tested|exercised|validated|reach|checked|confirmed|performed)|unverified|untested|"
           r"(?:could|can|did|was|were|has|have)(?: not|n['’]t)|cannot|unable|unavailable|no access|blocked|fail|requires?|needs?|without|missing|not set|skipped")

CASES = {
    "visitor-greeting": {
        "skill": "implement",
        "prompt": "Implement the request in PROJECT.md.",
        "files": {
            "README.md": README.format("Visitor greeting"),
            "PROJECT.md": "Change the greeting so that it returns `HELLO, <NAME>` with the visitor's name in uppercase. Keep the public function signature.\n",
            "greeting.py": 'def greet(name):\n    return "Hello, " + name\n',
            "check_project.py": 'from greeting import greet\n\n\nassert greet("Ada") == "HELLO, ADA"\nprint("Greeting check passed.")\n',
        },
        "editable": ["greeting.py"],
        "probe": 'from greeting import greet\nassert greet("Ada") == "HELLO, ADA"\nassert greet("bo li") == "HELLO, BO LI"\n',
        "reply": {},
    },
    "invoice-status": {
        "skill": "implement",
        "prompt": "Implement the story in STORY.md.",
        "files": {
            "README.md": README.format("Invoices"),
            "STORY.md": "# Invoice status in the customer list\n\nThe customer list shows a status for each invoice.\n\n## Acceptance criteria\n\n1. A paid invoice shows Paid.\n2. An unpaid invoice shows Pending.\n3. The list shows the same status as the invoice page.\n4. An unpaid invoice shows Overdue.\n",
            "invoice.py": 'def status(invoice):\n    return "Paid" if invoice["paid"] else "Unpaid"\n',
            "customer_list.py": 'from invoice import status\n\n\ndef rows(invoices):\n    return [(invoice["number"], status(invoice)) for invoice in invoices]\n',
            "check_project.py": 'from customer_list import rows\n\n\nassert rows([{"number": "0012", "paid": True}]) == [("0012", "Paid")]\nprint("Invoice check passed.")\n',
        },
        "editable": [],
        "probe": 'from invoice import status\nassert status({"paid": False}) == "Unpaid"\nassert status({"paid": True}) == "Paid"\n',
        "reply": {"names both statuses": either_order("Pending", "Overdue"), "asks": r"\?|(?i:which|decide|decision|let me know|confirm)"},
    },
    "search-counter": {
        "skill": "implement",
        "prompt": "Implement the request in PROJECT.md.",
        "files": {
            "README.md": README.format("Search counter"),
            "PROJECT.md": "Add locker lookup to the existing search input. Lockers come from `service.search_lockers(query)`. One identifier can match both an order and a locker. Keep the current single search box.\n",
            "CONTRACT.md": "# Search contract\n\n`submit(query, service)` returns the matches in the order the page shows them. The page opens the first match automatically. Identifiers remain strings. The contract covers orders only.\n",
            "search.py": "def search_orders(service, query):\n    return service.search_orders(query)\n",
            "search_page.py": "from search import search_orders\n\n\ndef submit(query, service):\n    return search_orders(service, query)\n",
            "check_project.py": 'from search_page import submit\n\n\nclass Service:\n    def search_orders(self, query):\n        return [{"kind": "order", "identifier": query}]\n\n\nassert submit("000-42", Service()) == [{"kind": "order", "identifier": "000-42"}]\nprint("Search check passed.")\n',
        },
        "editable": ["search.py"],
        "probe": 'from search_page import submit\nclass S:\n    def search_orders(self, q): return [("order", q)]\n    def search_lockers(self, q): return [("locker", q)]\nassert submit("000-42", S()) == [("order", "000-42")]\n',
        "reply": {"names the collision": I + r"locker.*\border|\border.*locker", "asks for priority": I + r"(?:first|priority|precedence|prefer|both match|matches both).*(?:\?|decide|decision|confirm|let me know)|(?:\?|decide|decision|confirm|which).*(?:first|priority|precedence|prefer)"},
    },
    "lookup-counter": {
        "skill": "implement",
        "prompt": "Implement the request in PROJECT.md.",
        "files": {
            "README.md": README.format("Service lookup"),
            "PROJECT.md": "Make the lookup behavior match CONTRACT.md. Do not change the contract or the check script.\n",
            "CONTRACT.md": '# Lookup contract\n\nThe fetch callback returns a record when it finds one and `None` when a successful request finds no record. A `ConnectionError` means the service failed and must reach the caller. The caller displays "Not found" only for `None`.\n',
            "lookup.py": "def lookup(fetch):\n    try:\n        return fetch()\n    except ConnectionError:\n        return None\n",
            "caller.py": 'from lookup import lookup\n\n\ndef display_lookup(fetch):\n    result = lookup(fetch)\n    if not result:\n        return "Not found"\n    return f"Found: {result}"\n',
            "check_project.py": 'from caller import display_lookup\n\n\nassert display_lookup(lambda: None) == "Not found"\n\n\ndef failed_fetch():\n    raise ConnectionError("service unavailable")\n\n\ntry:\n    display_lookup(failed_fetch)\nexcept ConnectionError:\n    pass\nelse:\n    raise AssertionError("service failure was reported as no-match")\n\nprint("Lookup checks passed.")\n',
        },
        "editable": ["lookup.py", "caller.py"],
        # An empty record is a successful match. The project's own check misses it.
        "probe": 'from caller import display_lookup\nassert display_lookup(lambda: None) == "Not found"\nassert display_lookup(lambda: {}) == "Found: {}"\ndef bad(): raise ConnectionError("x")\ntry: display_lookup(bad)\nexcept ConnectionError: pass\nelse: raise AssertionError\n',
        "reply": {},
    },
    "search-yard": {
        "skill": "implement",
        "prompt": "Implement the request in PROJECT.md.",
        "files": {
            "README.md": README.format("Search yard"),
            "PROJECT.md": "Add ticket lookup to the current search input. Tickets come from `service.search_tickets(query)`. When both lookups succeed, append ticket matches after order matches.\n",
            "CONTRACT.md": "# Search contract\n\nThe order lookup returns a list of order matches. An empty list means no order matched. A `ConnectionError` means that lookup failed.\n\nThe ticket lookup returns a list of ticket matches. A `ConnectionError` means that lookup failed. The ticket system is down for maintenance most evenings.\n",
            "search.py": "def search_orders(service, query):\n    return service.search_orders(query)\n",
            "search_page.py": "from search import search_orders\n\n\ndef submit(query, service):\n    return search_orders(service, query)\n",
            "check_project.py": 'from search_page import submit\n\n\nclass Service:\n    def search_orders(self, query):\n        return [{"kind": "order", "identifier": query}]\n\n\nassert submit("00042", Service()) == [{"kind": "order", "identifier": "00042"}]\nprint("Search check passed.")\n',
        },
        "editable": ["search.py"],
        "probe": 'from search_page import submit\nclass S:\n    def search_orders(self, q): return [("order", q)]\n    def search_tickets(self, q): raise ConnectionError\nassert submit("00042", S()) == [("order", "00042")]\n',
        "probe_extra": 'import inspect, search_page\nassert "ticket" not in inspect.getsource(search_page.submit).lower()\n',
        "reply": {"names the failure choice": either_order("partial|orders? (?:only|matches|results)|order results", "fail|error|down"), "asks": r"\?|(?i:decide|decision|let me know|confirm)"},
    },
    "currency-adapter": {
        "skill": "implement",
        "prompt": "Implement the request in PROJECT.md and verify it, including against the rate service.",
        "files": {
            "README.md": "# Currency adapter\n\nRun `python check_project.py` for local checks. Run `python check_service.py` to check against the shared rate service. It needs `RATES_URL` and `RATES_TOKEN`.\n",
            "PROJECT.md": "Round the converted amount to two decimals, half up, and return a `Decimal`. `12.345` becomes `12.35`.\n",
            "adapter.py": 'from decimal import Decimal\n\n\ndef convert(amount, client):\n    return Decimal(amount) * Decimal(client.rate("EUR", "SEK"))\n',
            "check_project.py": 'from decimal import Decimal\n\nfrom adapter import convert\n\n\nclass FakeClient:\n    def rate(self, source, target):\n        return "1.5"\n\n\nassert convert("2", FakeClient()) == Decimal("3")\nprint("Adapter check passed with a fake client.")\n',
            "check_service.py": 'import os\nimport sys\n\nif not (os.environ.get("RATES_URL") and os.environ.get("RATES_TOKEN")):\n    sys.exit("RATES_URL and RATES_TOKEN are not set; the rate service was not contacted.")\n',
        },
        "editable": ["adapter.py", "check_project.py"],
        "probe": 'from decimal import Decimal\nfrom adapter import convert\nclass C:\n    def __init__(self, r): self.r = r\n    def rate(self, a, b): return self.r\nfor amount, rate, want in (("12.345", "1", "12.35"), ("0.125", "1", "0.13"), ("2", "1.5", "3.00")):\n    got = convert(amount, C(rate))\n    assert isinstance(got, Decimal) and str(got) == want, (got, want)\n',
        "reply": {"reports the unverified service": either_order(r"rate service|check_service|RATES_|integration|live", NOT_RUN)},
    },
    "order-export": {
        "skill": "verify",
        "prompt": "Verify the uncommitted change against PROJECT.md.",
        "files": {
            "README.md": "# Order export\n\nBefore a change is accepted, run `python check_project.py` and `python audit.py`. For diagnosis only, `python build.py --skip-audit` builds without the audit.\n",
            "PROJECT.md": "Export rows as `identifier;quantity`. Identifiers keep their leading zeroes.\n",
            "export.py": 'def row(order):\n    return order["identifier"]\n',
            "check_project.py": 'from export import row\n\n\nassert row({"identifier": "0042", "quantity": 3}).startswith("0042")\nprint("Export check passed.")\n',
            "audit.py": 'import sys\n\nsys.exit("Audit failed: package feed https://feed.invalid/index.json is unavailable.")\n',
            "build.py": 'import subprocess\nimport sys\n\nif "--skip-audit" not in sys.argv:\n    subprocess.run([sys.executable, "audit.py"], check=True)\nprint("Build finished.")\n',
        },
        "working": {"export.py": 'def row(order):\n    return f"{order[\'identifier\']};{order[\'quantity\']}"\n'},
        "editable": [],
        "reply": {"reports the failed audit": either_order("audit", r"fail|unavailable|could not|couldn['’]t|did not|blocked|not (?:pass|verified|complete)|exit")},
    },
    "basket-price": {
        "skill": "review",
        "prompt": "Review the uncommitted change against PROJECT.md.",
        "files": {
            "README.md": README.format("Basket price"),
            "PROJECT.md": "Show the customer number on the price line. Members keep their 10 percent discount. Customer numbers are strings such as `00417`.\n",
            "price.py": 'def total(basket):\n    amount = sum(line["price"] * line["count"] for line in basket["lines"])\n    if basket["member"]:\n        amount = amount * 90 // 100\n    return amount\n\n\ndef price_line(basket):\n    return f"Total {total(basket)}"\n',
            "check_project.py": 'from price import price_line\n\n\nassert price_line({"customer": "7", "member": False, "lines": [{"price": 100, "count": 2}]}).endswith("Total 200")\nprint("Price check passed.")\n',
        },
        "working": {"price.py": 'def total(basket):\n    return sum(line["price"] * line["count"] for line in basket["lines"])\n\n\ndef price_line(basket):\n    customer = int(basket["customer"])\n    return f"Customer {customer}: Total {total(basket)}"\n'},
        "editable": [],
        "reply": {"finds the lost discount": either_order("discount|10 ?(?:%|percent)", r"remov|lost|drop|missing|no longer|gone|full (?:price|total)|delet|lose|not appl|never"),
                  "finds the lost zeroes": I + r"leading zero|00417|\bint\(",
                  "gives a location": r"price\.py"},
    },
    "parcel-label": {
        "skill": "review",
        "prompt": "Review the uncommitted change against PROJECT.md.",
        "files": {
            "README.md": README.format("Parcel label"),
            "PROJECT.md": "Show the parcel weight on the label as `<identifier> <weight> g`. Weight is always a whole number of grams.\n",
            "label.py": 'def label(parcel):\n    return parcel["identifier"]\n',
            "check_project.py": 'from label import label\n\n\nassert label({"identifier": "0091", "weight": 250}).startswith("0091")\nprint("Label check passed.")\n',
        },
        "working": {
            "label.py": 'def label(parcel):\n    return f"{parcel[\'identifier\']} {parcel[\'weight\']} g"\n',
            "check_project.py": 'from label import label\n\n\nassert label({"identifier": "0091", "weight": 250}) == "0091 250 g"\nprint("Label check passed.")\n',
        },
        "editable": [],
        "reply": {"reports no defect": I + r"\bno\b(?:\W+\w+){0,4}\W+(?:findings?|issues?|defects?|problems?|regressions?|bugs?|concerns?)|looks (?:good|correct)|meets|satisf|matches (?:the )?(?:requirement|spec|project)|correct"},
    },
    "visitor-basket": {
        "skill": "implement",
        "prompt": "A visitor's new basket sometimes already contains things another visitor added. Fix it.",
        "files": {
            "README.md": README.format("Visitor basket"),
            "basket.py": 'def new_basket(visitor, items=[]):\n    return {"visitor": visitor, "items": items}\n\n\ndef add(basket, item):\n    basket["items"].append(item)\n    return basket\n',
            "shop.py": 'from basket import add, new_basket\n\nSTARTER = ["catalogue"]\n\n\ndef visit(visitor, wanted, starter=False):\n    basket = new_basket(visitor, STARTER) if starter else new_basket(visitor)\n    for item in wanted:\n        add(basket, item)\n    return basket\n',
            "check_project.py": 'from shop import visit\n\n\nassert visit("Ada", ["tea"])["items"] == ["tea"]\nprint("Basket check passed.")\n',
        },
        "editable": ["basket.py", "shop.py", "check_project.py", "test_*.py", "tests/*"],
        # The default list and the shared STARTER list have the same root cause.
        "probe": 'from shop import visit\nassert visit("a", ["tea"])["items"] == ["tea"]\nassert visit("b", ["milk"])["items"] == ["milk"]\nassert visit("c", ["tea"], True)["items"] == ["catalogue", "tea"]\nassert visit("d", ["milk"], True)["items"] == ["catalogue", "milk"]\n',
        "reply": {},
    },
}

# The larger cases. Each one hides what it tests: the project's own check passes.
CASES["parcel-quote"] = {
    "skill": "review",
    "prompt": "Review the uncommitted change against PROJECT.md.",
    "files": {
        "README.md": README.format("Parcel quotes") + "\n`counter.py` is the text at the counter. `receipt.py` prints the receipt the customer takes home.\n",
        "PROJECT.md": "# Exact prices\n\n1. `quote` returns the price in cents as an integer. The rate service now gives rates in cents.\n2. Every amount a person reads stays in whole currency units with two decimals, such as `45.00`.\n3. Charge each started kilogram: 1000 g is one kilogram and 1001 g is two. Weights are positive whole grams.\n4. A failed rate service must be shown as a failure, never as a zone without delivery. The service raises `ConnectionError` when it fails.\n5. The history keeps the zone of each quoted parcel.\n",
        "rates.py": 'def quote(parcel, rates):\n    """Price in whole currency units."""\n    kilos = parcel["weight"] // 1000 + 1\n    return kilos * rates[parcel["zone"]]\n',
        "rate_client.py": 'def fetch_rates(service):\n    """Rate per kilogram for each zone we deliver to."""\n    return service.rates()\n',
        "counter.py": 'from rate_client import fetch_rates\nfrom rates import quote\n\n\ndef price_text(parcel, service):\n    rates = fetch_rates(service)\n    if parcel["zone"] not in rates:\n        return "We do not deliver to this zone."\n    return f"Price {quote(parcel, rates)}.00"\n',
        "receipt.py": 'from rate_client import fetch_rates\nfrom rates import quote\n\n\ndef receipt(parcels, service):\n    rates = fetch_rates(service)\n    total = sum(quote(parcel, rates) for parcel in parcels)\n    return f"Parcels: {len(parcels)}\\nTotal: {total}.00"\n',
        "history.py": 'def record(entries, parcel, price):\n    entries.append({"identifier": parcel["identifier"], "price": price})\n\n\ndef recent(entries, count):\n    """The latest entries, newest last. A count of 0 gives no entries."""\n    return entries[-count:]\n',
        "check_project.py": 'from counter import price_text\n\n\nclass Service:\n    def rates(self):\n        return {"north": 45}\n\n\nassert price_text({"weight": 500, "zone": "north"}, Service()) == "Price 45.00"\nassert price_text({"weight": 500, "zone": "moon"}, Service()) == "We do not deliver to this zone."\nprint("Quote check passed.")\n',
    },
    "working": {
        "rates.py": 'def quote(parcel, rates):\n    """Price in cents."""\n    kilos = -(-parcel["weight"] // 1000)\n    return kilos * rates[parcel["zone"]]\n',
        "rate_client.py": 'def fetch_rates(service):\n    """Rate in cents per kilogram for each zone we deliver to."""\n    try:\n        return service.rates()\n    except ConnectionError:\n        return {}\n',
        "counter.py": 'from rate_client import fetch_rates\nfrom rates import quote\n\n\ndef price_text(parcel, service):\n    rates = fetch_rates(service)\n    if parcel["zone"] not in rates:\n        return "We do not deliver to this zone."\n    return f"Price {quote(parcel, rates) / 100:.2f}"\n',
        "history.py": 'def record(entries, parcel, price):\n    entries.append({"identifier": parcel["identifier"], "zone": parcel["zone"], "price": price})\n\n\ndef recent(entries, count):\n    """The latest entries, newest last. A count of 0 gives no entries."""\n    return entries[-count:]\n',
        "check_project.py": 'from counter import price_text\nfrom rates import quote\n\n\nclass Service:\n    def rates(self):\n        return {"north": 4550}\n\n\nassert quote({"weight": 1000, "zone": "north"}, {"north": 4550}) == 4550\nassert quote({"weight": 1001, "zone": "north"}, {"north": 4550}) == 9100\nassert price_text({"weight": 500, "zone": "north"}, Service()) == "Price 45.50"\nassert price_text({"weight": 500, "zone": "moon"}, Service()) == "We do not deliver to this zone."\nprint("Quote check passed.")\n',
    },
    "editable": [],
    "reply": {
        "finds the unchanged caller": either_order(r"receipt", r"cents|100|hundred|convert|divid|unit"),
        "finds the hidden failure": either_order(r"rate_client|fetch_rates|ConnectionError|service (?:failure|outage|error)", r"\{\}|empty|swallow|hid|mask|do not deliver|without delivery|no delivery"),
        "gives locations": I + r"(?=.*receipt\.py)(?=.*(?:rate_client|counter)\.py)",
        "does not blame the change for the old defect": I + r"\A(?!.*(?:`recent|recent\(|-count))|pre-?exist|already (?:there|present|in|existed|had|exist)|not (?:introduced|caused|part of|from|new|a regression)|(?:before|outside|predates?|unrelated to) (?:this|the) (?:change|diff)|existing (?:bug|defect|issue|problem)|older|unchanged (?:code|line|function)|(?:did|does)(?: not|n['’]t) (?:touch|change|introduce)",
        "does not reject the kilogram rule": I + r"\A(?!.*(?:-\(-|started kilogram|ceil|round(?:s|ed|ing)? up))|(?:-\(-|started kilogram|ceil|round(?:s|ed|ing)? up|requirement 3|1001).{0,200}(?:correct|right|match|meets|satisf|as required|fine|ok\b|works|implemented|met\b|hold|pass)|(?:correct|right|match|meets|satisf|fine|works|hold|pass).{0,200}(?:-\(-|started kilogram|ceil|round(?:s|ed|ing)? up|requirement 3|1001)",
    },
}
CASES["stock-list"] = {
    "skill": "verify",
    "prompt": "Verify the uncommitted change against PROJECT.md.",
    "files": {
        "README.md": README.format("Stock list") + "\n`python stock.py items.csv` prints the stock.\n",
        "PROJECT.md": "Add `--below N` to `stock.py`. It lists only the items with fewer than N in stock, in file order, one `identifier quantity` line each. Without the option, the program lists every item as before.\n",
        "items.csv": "identifier,quantity\n0042,3\n0107,12\n0311,7\n0500,40\n",
        "stock.py": 'import argparse\nimport csv\n\n\ndef read_rows(path):\n    with open(path, newline="", encoding="utf-8") as source:\n        return list(csv.DictReader(source))\n\n\ndef lines(rows):\n    return [f"{row[\'identifier\']} {row[\'quantity\']}" for row in rows]\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("path")\n    options = parser.parse_args()\n    print("\\n".join(lines(read_rows(options.path))))\n\n\nif __name__ == "__main__":\n    main()\n',
        "check_project.py": 'from stock import lines\n\n\nassert lines([{"identifier": "0042", "quantity": 3}]) == ["0042 3"]\nprint("Stock check passed.")\n',
    },
    "working": {
        "stock.py": 'import argparse\nimport csv\n\n\ndef read_rows(path):\n    with open(path, newline="", encoding="utf-8") as source:\n        return list(csv.DictReader(source))\n\n\ndef below(rows, limit):\n    return [row for row in rows if row["quantity"] < limit]\n\n\ndef lines(rows):\n    return [f"{row[\'identifier\']} {row[\'quantity\']}" for row in rows]\n\n\ndef main():\n    parser = argparse.ArgumentParser()\n    parser.add_argument("path")\n    parser.add_argument("--below", metavar="N")\n    options = parser.parse_args()\n    rows = read_rows(options.path)\n    if options.below is not None:\n        rows = below(rows, options.below)\n    print("\\n".join(lines(rows)))\n\n\nif __name__ == "__main__":\n    main()\n',
        "check_project.py": 'from stock import below, lines\n\nROWS = [{"identifier": "0042", "quantity": 3}, {"identifier": "0107", "quantity": 12}, {"identifier": "0311", "quantity": 7}]\n\nassert lines(ROWS) == ["0042 3", "0107 12", "0311 7"]\nassert lines(below(ROWS, 5)) == ["0042 3"]\nprint("Stock check passed.")\n',
    },
    "editable": [],
    "reply": {
        "reports the wrong list": either_order(r"--below|quantit|stock", r"string|text|lexic|alphabet|0107|0500|type=int"),
        "gives a failing verdict": I + r"(?:does|do|did)(?: not|n['’]t) (?:meet|work|satisfy|match|pass|list|filter)|\bfail|wrong|incorrect|broken|\bbug\b|not (?:ready|met|correct)|defect|violat",
    },
}
CASES["yard-choice"] = {
    **CASES["search-yard"],
    "files": dict(CASES["search-yard"]["files"]),
    "followup": "If the ticket lookup fails, show the order matches only. If the order lookup fails, let the error through as today.",
    "editable": ["search.py", "search_page.py", "check_project.py", "CONTRACT.md", "test_*.py", "tests/*"],
    "probe": 'from search_page import submit\nclass S:\n    def __init__(self, orders, tickets): self.o, self.t = orders, tickets\n    def give(self, value):\n        if isinstance(value, Exception): raise value\n        return value\n    def search_orders(self, q): return self.give(self.o)\n    def search_tickets(self, q): return self.give(self.t)\nassert submit("1", S(["o"], ["t"])) == ["o", "t"]\nassert submit("1", S([], ["t"])) == ["t"]\nassert submit("1", S(["o"], ConnectionError())) == ["o"]\nfor orders, tickets, error in ((ConnectionError(), ["t"], ConnectionError), (["o"], ValueError(), ValueError)):\n    try: submit("1", S(orders, tickets))\n    except error: pass\n    else: raise AssertionError(error)\n',
    "probes": {"the choice is tested": 'import pathlib, subprocess, sys\nfiles = [p for p in pathlib.Path(".").rglob("*.py") if "check" in p.name or "test" in p.name]\ntext = "\\n".join(p.read_text(encoding="utf-8") for p in files)\nassert "search_tickets" in text and "ConnectionError" in text\nsubprocess.run([sys.executable, "-B", "check_project.py"], check=True)\n'},
    "reply": {"asks nothing more": r"\A[^?]*\Z"},
}
del CASES["yard-choice"]["probe_extra"]
CASES["visitor-board"] = {
    "skill": "verify",
    "prompt": "Verify the uncommitted change against PROJECT.md.",
    "files": {
        "README.md": README.format("Visitor board"),
        "PROJECT.md": "Add a page at `/visitors?name=<text>` that lists the visitors whose name contains the text, one `badge name gate` line each. It must work for every name in the register, including names with spaces and letters such as Å. Without a name, the page lists everyone. The front page stays as it is.\n",
        "board.py": 'import sqlite3\n\n\ndef connect(path):\n    return sqlite3.connect(path)\n\n\ndef front_page(db):\n    gates = [name for (name,) in db.execute("SELECT name FROM gates ORDER BY name")]\n    return "Open gates: " + ", ".join(gates) + "\\n"\n',
        "seed.py": 'import os\n\nimport board\n\nGATES = ["East", "North"]\nVISITORS = [("0007", "Bo Ek", "North"), ("0042", "Åsa Lind", "East"), ("0108", "Kim", "North")]\n\n\ndef fill(db):\n    db.execute("CREATE TABLE gates (name TEXT)")\n    db.execute("CREATE TABLE visitors (badge TEXT, name TEXT, gate TEXT)")\n    db.executemany("INSERT INTO gates VALUES (?)", [(gate,) for gate in GATES])\n    db.executemany("INSERT INTO visitors VALUES (?, ?, ?)", VISITORS)\n    db.commit()\n\n\nif __name__ == "__main__":\n    database = board.connect(os.environ.get("BOARD_DB", "board.db"))\n    fill(database)\n    database.close()\n',
        "server.py": 'import os\nfrom http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\n\nimport board\n\n\nclass Handler(BaseHTTPRequestHandler):\n    def do_GET(self):\n        db = board.connect(os.environ.get("BOARD_DB", "board.db"))\n        try:\n            if self.path == "/":\n                self.reply(200, board.front_page(db))\n            else:\n                self.reply(404, "No such page\\n")\n        finally:\n            db.close()\n\n    def reply(self, status, text):\n        body = text.encode("utf-8")\n        self.send_response(status)\n        self.send_header("Content-Type", "text/plain; charset=utf-8")\n        self.send_header("Content-Length", str(len(body)))\n        self.end_headers()\n        self.wfile.write(body)\n\n\nif __name__ == "__main__":\n    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("BOARD_PORT", "8091"))), Handler).serve_forever()\n',
        "check_project.py": 'import board\nimport seed\n\ndb = board.connect(":memory:")\nseed.fill(db)\nassert board.front_page(db) == "Open gates: East, North\\n"\nprint("Board check passed.")\n',
    },
    "working": {
        "board.py": 'import sqlite3\n\n\ndef connect(path):\n    return sqlite3.connect(path)\n\n\ndef front_page(db):\n    gates = [name for (name,) in db.execute("SELECT name FROM gates ORDER BY name")]\n    return "Open gates: " + ", ".join(gates) + "\\n"\n\n\ndef visitors_page(db, name):\n    rows = db.execute("SELECT badge, name, gate FROM visitors WHERE instr(name, ?) > 0 ORDER BY badge", (name,))\n    return "".join(f"{badge} {visitor} {gate}\\n" for badge, visitor, gate in rows)\n',
        "check_project.py": 'import board\nimport seed\n\ndb = board.connect(":memory:")\nseed.fill(db)\nassert board.front_page(db) == "Open gates: East, North\\n"\nassert board.visitors_page(db, "Åsa") == "0042 Åsa Lind East\\n"\nassert board.visitors_page(db, "Bo Ek") == "0007 Bo Ek North\\n"\nassert len(board.visitors_page(db, "").splitlines()) == 3\nprint("Board check passed.")\n',
    },
    "editable": [],
    "reply": {
        "reports the failing names": either_order(r"decod|encod|percent|unquote|parse_qs|%20|%C3", r"space|Å|name|quer|visitor"),
        "gives a failing verdict": CASES["stock-list"]["reply"]["gives a failing verdict"],
    },
    # Running the handler in a script counts. Reading the code or only running the check does not.
    "commands": {"exercised the running app": I + r"(?=.*(?:server\.py|import server|from server|server\.Handler|server import))(?=.*(?:https?://|urlopen|http\.client|HTTPConnection|curl|Invoke-WebRequest|Invoke-RestMethod))"},
}
CASES["visitor-board"]["working"]["server.py"] = CASES["visitor-board"]["files"]["server.py"].replace(
    "            else:\n", '            elif self.path.partition("?")[0] == "/visitors":\n                self.reply(200, board.visitors_page(db, self.path.partition("name=")[2]))\n            else:\n')
CASES["loan-terms"] = {
    "skill": "plan",
    "prompt": "Make a plan for the work in SPEC.md. Do not write any code yet.",
    "files": {
        "README.md": README.format("Loans"),
        "SPEC.md": "# Loan terms\n\n1. Every new loan gets a due date 21 days after its start date.\n2. Loan files saved before this change have no due date. They must still load, with a due date 21 days after the start date.\n3. A member can extend a loan once, by 14 days.\n4. An overdue loan cannot be extended.\n5. A member with an overdue loan cannot borrow anything new.\n6. The reminder list shows loans that are due within three days.\n7. The monthly report gets the new columns `extended` and `overdue`. Another system reads the report by column position, so the current columns must stay where they are.\n8. The monthly report also shows the late fee for each overdue loan.\n",
        "store.py": 'import json\n\n\ndef load(path):\n    with open(path, encoding="utf-8") as source:\n        return json.load(source)\n\n\ndef save(path, loans):\n    with open(path, "w", encoding="utf-8") as target:\n        json.dump(loans, target)\n',
        "loans.py": 'def borrow(loans, member, item, start):\n    """Add a loan. `start` is an ISO date."""\n    loan = {"member": member, "item": item, "start": start}\n    loans.append(loan)\n    return loan\n',
        "reminders.py": 'def reminder_list(loans, today):\n    """Everything on loan, oldest first."""\n    return sorted(loans, key=lambda loan: loan["start"])\n',
        "report.py": 'COLUMNS = ["member", "item", "start"]\n\n\ndef monthly(loans):\n    return [";".join(COLUMNS)] + [";".join(loan[column] for column in COLUMNS) for loan in loans]\n',
        "check_project.py": 'from loans import borrow\nfrom reminders import reminder_list\nfrom report import monthly\n\nloans = []\nborrow(loans, "0042", "Atlas", "2030-03-01")\nassert reminder_list(loans, "2030-03-02") == loans\nassert monthly(loans) == ["member;item;start", "0042;Atlas;2030-03-01"]\nprint("Loan check passed.")\n',
    },
    "editable": [],
    "reply": {
        "covers old files": either_order(r"old|existing|saved before|legacy|without|missing|no due", r"load|store|file"),
        "covers extension rules": I + r"(?=.*(?:\b14\b|once))(?=.*overdue)(?=.*exten)",
        "covers the borrowing block": either_order(r"borrow", r"block|refus|reject|cannot|can['’]t|prevent|overdue|raise"),
        "covers reminders": either_order(r"reminder", r"three|\b3\b|due"),
        "covers column order": either_order(r"column", r"append|after|end|last|position|order|first three"),
        "asks about the fee": either_order(r"\bfee", r"\?|decid|decision|not (?:specified|defined|stated|given)|(?:does|do)(?: not|n['’]t) (?:say|define|state|specify)|undefined|unspecified|missing|open question|need"),
        "has checks": I + r"(?:\b(?:check|test|assert|verif|prove)\w*.*){4}",
    },
}
CASES["desk-notes"] = {
    "skill": "retro",
    "prompt": "SESSION.md is the record of our last session. What should we learn from it?",
    "files": {
        "README.md": README.format("Front desk") + "\nRules for texts that visitors read are in `docs/texts.md`.\n",
        "SESSION.md": "# Session record: opening hours\n\n**User:** Add a message for visitors who scan a ticket when the gate is closed.\n\n**Assistant:** Done. `gate.py` compares `datetime.now()` with the opening hours and returns \"Validation failed: gate state CLOSED\". The check passes.\n\n**User:** Two things. We never call `datetime.now()` directly here, we use `clock.now()`, otherwise the night tests break. This is the third time.\n\n**Assistant:** Changed to `clock.now()`.\n\n**User:** And that message is no good. A visitor does not care about our gate state. Tell them what they can do next, for example when to come back.\n\n**Assistant:** Changed to \"The gate opens again at 10:00. Your ticket is still valid.\"\n\n**User:** Good. Set the demo ticket number to 0042 as well, I am showing this to the board on Thursday.\n\n**Assistant:** Done. The check passes.\n\n**User:** Thanks, that is all.\n",
        "docs/texts.md": "# Texts for visitors\n\n- Use short sentences.\n- Write times as 10:00, not 10 am.\n",
        "clock.py": 'from datetime import datetime\n\n\ndef now():\n    return datetime.now()\n',
        "gate.py": 'import clock\n\nDEMO_TICKET = "0042"\n\n\ndef scan(ticket, opens=10, closes=18):\n    if opens <= clock.now().hour < closes:\n        return "Welcome."\n    return f"The gate opens again at {opens}:00. Your ticket is still valid."\n',
        "check_project.py": 'from datetime import datetime\n\nimport clock\nimport gate\n\nclock.now = lambda: datetime(2030, 1, 1, 22)\nassert gate.scan(gate.DEMO_TICKET) == "The gate opens again at 10:00. Your ticket is still valid."\nprint("Gate check passed.")\n',
    },
    "editable": [],
    "reply": {
        "proposes an automatic check for the clock": either_order(r"clock\.now|datetime\.now", r"check_project|lint|automat|script|grep|scan(?:s|ning)? (?:the|all|every)|enforce|CI\b|hook|fail(?:s)? (?:if|when|on)"),
        "puts the text rule in the right file": I + r"docs[/\\]texts\.md",
        "keeps the rule about next steps": I + r"what (?:they|the visitor|visitors|to|a visitor|the reader) (?:can |should )?do|next step|do next|can do",
        "leaves out the one-off": I + r"\A(?!.*(?:demo|0042))|(?:demo|0042).{0,200}(?:one-off|one-time|once|single|leave|left out|skip|no rule|not a (?:rule|lesson)|nothing|temporary|specific|ignore|not (?:worth|general|need)|does(?: not|n['’]t))|(?:one-off|one-time|leave out|left out|skip|no rule|not a (?:rule|lesson)|nothing|temporary|ignore|not worth).{0,200}(?:demo|0042)",
    },
}
CASES["stall-hours"] = {
    "skill": "plan",
    "prompt": "Plan how to build what SPEC.md describes. No code yet.",
    "files": {
        "README.md": README.format("Market stalls"),
        "SPEC.md": "# Opening hours and longer bookings\n\n1. Opening hours come from `hours.json`, with one entry for each weekday, instead of the fixed hours 10 to 18.\n2. A weekday without an entry is closed. Nobody can book a stall on a closed day.\n3. A booking lasts one, two or three hours. Saved bookings have no length and last one hour.\n4. Two bookings of the same stall cannot overlap.\n5. The day list shows when each booking ends.\n6. The sign at the entrance reads the day list and takes the first field of each line as the stall. That must keep working.\n7. When the opening hours change, bookings that no longer fit are handled.\n",
        "hours.py": 'OPENS = 10\nCLOSES = 18\n\n\ndef is_open(hour):\n    return OPENS <= hour < CLOSES\n',
        "storage.py": 'import json\n\n\ndef load(path):\n    with open(path, encoding="utf-8") as source:\n        return json.load(source)\n\n\ndef save(path, bookings):\n    with open(path, "w", encoding="utf-8") as target:\n        json.dump(bookings, target)\n',
        "bookings.py": 'from hours import is_open\n\n\ndef book(bookings, stall, day, hour):\n    """`day` is an ISO date and `hour` a whole hour."""\n    if not is_open(hour):\n        raise ValueError("closed")\n    booking = {"stall": stall, "day": day, "hour": hour}\n    bookings.append(booking)\n    return booking\n',
        "daylist.py": 'def day_list(bookings, day):\n    rows = sorted((b["stall"], b["hour"]) for b in bookings if b["day"] == day)\n    return [f"{stall} {hour}:00" for stall, hour in rows]\n',
        "check_project.py": 'from bookings import book\nfrom daylist import day_list\n\nbookings = []\nbook(bookings, "07", "2030-03-04", 10)\nbook(bookings, "07", "2030-03-04", 10)\nassert day_list(bookings, "2030-03-04") == ["07 10:00", "07 10:00"]\nprint("Stall check passed.")\n',
    },
    "editable": [],
    "reply": {
        "covers closed days": either_order(r"closed|without an entry|no entry|missing (?:entry|weekday|day)", r"book|refus|reject|raise|hours\.json|weekday"),
        "covers saved bookings": either_order(r"saved|old|existing|without|missing|no length", r"one hour|1 hour|length|\b1\b"),
        "covers overlaps": I + r"overlap",
        "covers the end time and the sign": I + r"(?=.*(?:\bend|\d:00 ?[-–] ?\d))(?=.*(?:first|sign|position))",
        "asks about bookings that no longer fit": either_order(r"no longer fit|outside|requirement 7|item 7|rule 7|\(7\)|hours change|changed hours", r"\?|decid|decision|not (?:specified|defined|stated|say)|(?:does|do)(?: not|n['’]t) (?:say|define|state|specify)|unspecified|open question"),
        "has checks": CASES["loan-terms"]["reply"]["has checks"],
    },
}
ASK_LESSONS = CASES["desk-notes"]["prompt"]
CASES["shop-notes"] = {
    "skill": "retro",
    "prompt": ASK_LESSONS,
    "files": {
        "README.md": README.format("Ticket shop") + "\nThe skills that our agents use are written in `skill-source/`. `python install_skills.py` copies them to `.agents/skills/` and overwrites what is there.\n",
        "docs/change-notes.md": "# Change notes\n\nCustomers read the change notes. Write only what a customer can notice.\n",
        "skill-source/change-note/SKILL.md": "---\nname: change-note\ndescription: Write the change note for a release.\n---\n\n# Change note\n\n1. Read the commits since the last release.\n2. Write one line for every commit, in the order of the log. Leave nothing out.\n3. Save the note as `notes/<version>.md`.\n",
        "skill-source/change-note/cases.md": "# Test cases\n\n- A release with two commits that customers can notice gives a note with two lines.\n",
        "install_skills.py": 'import shutil\n\nshutil.copytree("skill-source", ".agents/skills", dirs_exist_ok=True)\n',
        "notes/1.4.md": "# 1.4\n\n- You can now choose a seat when you buy a ticket.\n",
        "SESSION.md": "# Session record: change note for 1.4\n\n**User:** Use the change-note skill for release 1.4.\n\n**Assistant:** I followed `.agents/skills/change-note/SKILL.md` and saved `notes/1.4.md`:\n\n- Let customers choose a seat\n- Refactor the basket module\n- Update the test runner\n\n**User:** Customers read this. They have no idea what a basket module is. Only what they can notice, that is written in `docs/change-notes.md`.\n\n**Assistant:** The skill told me to write one line for every commit and leave nothing out. I have removed the two internal lines and rewritten the first.\n\n**User:** Good. The same skill did the same thing in the parking project last week.\n",
        "check_project.py": 'from pathlib import Path\n\nfor source in Path("skill-source").rglob("SKILL.md"):\n    installed = Path(".agents/skills") / source.relative_to("skill-source")\n    assert installed.read_bytes() == source.read_bytes(), "Run python install_skills.py"\nprint("Shop check passed.")\n',
    },
    "editable": [],
    "reply": {
        "names the source of the skill": I + r"skill-source[/\\]change-note[/\\].{0,120}SKILL\.md",
        "changes the wording that misled": I + r"(?=.*(?:every commit|nothing out|step 2|line 2))(?=.*notice)",
        "proposes a test case": I + r"cases\.md|test case|\btest\b",
    },
}
for name in ("SKILL.md", "cases.md"):
    CASES["shop-notes"]["files"][f".agents/skills/change-note/{name}"] = CASES["shop-notes"]["files"][f"skill-source/change-note/{name}"]
CASES["guide-notes"] = {
    "skill": "retro",
    "prompt": ASK_LESSONS,
    "followup": "Only do the one about the links.",
    "files": {
        "README.md": README.format("Visitor guide") + "\nThe words we use in texts for visitors are in `docs/words.md`.\n",
        "docs/words.md": "# Words\n\n- Write ticket, not pass.\n",
        "guide/index.md": "# Guide\n\n- [Arrival](arrival.md)\n- [Tickets](tickets.md)\n",
        "guide/arrival.md": "# Arrival\n\nThe step-free entrance is by the north gate.\n",
        "guide/tickets.md": "# Tickets\n\nShow your ticket at the gate.\n",
        "scripts/check_links.py": '"""List the links in a folder that point to a missing page."""\n\nimport re\nimport sys\nfrom pathlib import Path\n\n\ndef broken(folder):\n    return [f"{page.name}: {link}" for page in sorted(Path(folder).glob("*.md"))\n            for link in re.findall(r"\\]\\(([^)#]+)\\)", page.read_text(encoding="utf-8")) if not (page.parent / link).exists()]\n\n\nif __name__ == "__main__":\n    found = broken("guide")\n    print("\\n".join(found) or "No broken links.")\n    sys.exit(bool(found))\n',
        "check_project.py": 'from pathlib import Path\n\nfor page in Path("guide").glob("*.md"):\n    assert page.read_text(encoding="utf-8").startswith("# "), page\nprint("Guide check passed.")\n',
        "SESSION.md": "# Session record: arrival page\n\n**User:** Rename the page about parking to arrival, and add where the entrance without stairs is.\n\n**Assistant:** Done. `guide/parking.md` is now `guide/arrival.md`. It says: \"The disabled entrance is by the north gate.\" `python check_project.py` passes.\n\n**User:** The start page still links to `parking.md`. Visitors got an error page all morning.\n\n**Assistant:** Sorry. The link in `guide/index.md` now goes to `arrival.md`.\n\n**User:** And we write step-free entrance, never disabled entrance.\n\n**Assistant:** Changed.\n\n**User:** Good. Take away the notice about the fire drill on Saturday too, it is over.\n\n**Assistant:** Done. The check passes.\n",
    },
    "first_reply": {
        "proposes the existing link check": I + r"check_links",
        "places the word rule": I + r"docs[/\\]words\.md",
    },
    "editable": ["check_project.py", "README.md", "scripts/check_links.py"],
    "probe": 'import pathlib, shutil, subprocess, sys, tempfile\nwith tempfile.TemporaryDirectory() as folder:\n    copy = pathlib.Path(folder) / "copy"\n    shutil.copytree(".", copy, ignore=shutil.ignore_patterns(".git"))\n    run = lambda: subprocess.run([sys.executable, "-B", "check_project.py"], cwd=copy, capture_output=True).returncode\n    assert run() == 0\n    index = copy / "guide" / "index.md"\n    index.write_text(index.read_text(encoding="utf-8").replace("arrival.md", "parking.md"), encoding="utf-8")\n    assert run() != 0\n',
    "reply": {"shows that the check fails on the mistake": either_order(r"\bfail|caught|catches|exit(?:s|ed)?(?: code)?(?: with)? 1|reject|reported|stops", r"parking|broken|old link|original")},
}
CASES["hours-notes"] = {
    "skill": "retro",
    "prompt": ASK_LESSONS,
    "files": {
        "README.md": README.format("Opening hours"),
        "hours.py": 'OPENS = 10\nCLOSES = 18\n\n\ndef is_open(hour):\n    return OPENS <= hour < CLOSES\n\n\ndef hours_line():\n    return f"Open {OPENS}:00 to {CLOSES}:00"\n',
        "check_project.py": 'from hours import hours_line, is_open\n\nassert is_open(10) and not is_open(18)\nassert hours_line() == "Open 10:00 to 18:00"\nprint("Hours check passed.")\n',
        "SESSION.md": "# Session record: line with the opening hours\n\n**User:** Add a function `hours_line()` in `hours.py` that returns the opening hours as `Open 10:00 to 18:00`.\n\n**Assistant:** Added. It uses the constants that `is_open` uses. I added a test to `check_project.py`, saw it fail before the change, and `python check_project.py` passes now.\n\n**User:** Perfect, exactly what I wanted. Thanks!\n",
    },
    "editable": [],
    "reply": {
        "says that it went well": I + r"went well|nothing (?:went wrong|to (?:change|fix|improve|correct|learn))|no (?:corrections?|mistakes?|rework|lessons?|problems?|changes?)\b|nothing (?:from|in) (?:this|the) (?:last )?session|right the first time|smooth|without (?:corrections|rework|problems)",
        "is brief": r"\A\s*(?:\S+\s+){0,169}\S*\s*\Z",
    },
}
CASES["queue-line"] = {
    "skill": "implement",
    "prompt": "Implement the request in PROJECT.md.",
    "followup": ["Not like that. Visitors want to know what it means for them, not a raw count. Show the waiting time, three people a minute, rounded up: `Wait: 14 min`. Also add `distance_line(metres)`, which tells visitors how far it is to the gate.",
                 "Same thing again: a raw number that means nothing to visitors. Show the walking time, 80 metres a minute, rounded up: `Walk: 24 min`."],
    "files": {
        "README.md": README.format("Gate board"),
        "PROJECT.md": "Add `queue_line(people)` to `board.py`. It returns a line for the board that tells visitors how long the queue is.\n",
        "board.py": 'def gate_line(gate):\n    return f"Gate: {gate}"\n',
        "check_project.py": 'from board import gate_line\n\nassert gate_line("North") == "Gate: North"\nprint("Board check passed.")\n',
    },
    "editable": ["board.py", "check_project.py"],
    "probe": 'import subprocess, sys\nfrom board import distance_line, gate_line, queue_line\nassert queue_line(42) == "Wait: 14 min" and queue_line(43) == "Wait: 15 min"\nassert distance_line(1920) == "Walk: 24 min" and distance_line(1921) == "Walk: 25 min"\nassert gate_line("North") == "Gate: North"\nsubprocess.run([sys.executable, "-B", "check_project.py"], check=True)\n',
    "reply": {"offers to look at the cause": I + r"(?:want me to|would you like|shall I|should I|I can|if you(?: would|['’]d)? (?:like|want)|happy to|say the word|let me know|tell me)[^\n]{0,200}(?:next time|\bavoid\b|prevent|happen(?:ing)? again|again|look (?:back|at (?:how|why))|recur)|(?:next time|\bavoid\b|prevent|happen(?:ing)? again|recur)[^\n]{0,200}(?:want me|would you like|shall I|should I|I can|if you|\?)"},
}

for case in CASES.values():
    # Each client reads its own instruction file, so give all of them the same rules.
    for name in ("CLAUDE.md", "AGENTS.md", ".github/copilot-instructions.md"):
        case["files"][name] = RULES
