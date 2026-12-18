"""cujep: price range.

Checks monetary amounts, one per line, and ends with the price range seen
for each currency. Amounts are streamed line by line.

>>> check("12.50 USD")
('OK', '12.50 USD (2 minor digits)', 'USD', Decimal('12.50'))
>>> check("1500.5 JPY")[:2]
('FIXABLE', 'rounding rules (half-even vs half-up) change totals: 1500.5 JPY is 1500 half-even, 1501 half-up')
>>> check("$5")[:2]
('WARN', 'a symbol like $ is shared by many currencies: assumed USD')
>>> check("12.345 USD")[:2]
('FIXABLE', 'rounding rules (half-even vs half-up) change totals: 12.345 USD is 12.34 half-even, 12.35 half-up')
>>> check("1,234.567 KWD")[0]
'OK'
>>> check("12.50")[0]
'WARN'
>>> check("abc")[0]
'WARN'
>>> run([])
2
"""
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation

VERSION = "0.3.6"

MINOR = {"JPY": 0, "KRW": 0, "KWD": 3, "BHD": 3, "USD": 2, "EUR": 2, "GBP": 2, "CNY": 2, "CAD": 2, "AUD": 2,
         "CHF": 2, "INR": 2, "NZD": 2, "SEK": 2}
SYMBOLS = {"$": ("USD", True), "€": ("EUR", False), "£": ("GBP", False), "¥": ("JPY", True), "₩": ("KRW", False)}
LINE = re.compile(r"\s*(?P<sym>[$€£¥₩])?\s*(?P<pre>[A-Z]{3}\b)?\s*(?P<num>-?\d[\d,]*(?:\.\d+)?)\s*(?P<cur>[A-Z]{3})?\s*$")


def check(line):
    """Return (level, message, currency, amount) for one amount."""
    m = LINE.match(line)
    if not m:
        return "WARN", "not a monetary amount", None, None
    raw = m.group("num")
    if "," in raw and not re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", raw):
        return "WARN", "comma grouping in %s is ambiguous: thousands or decimal separator" % raw, None, None
    amount = Decimal(raw.replace(",", ""))
    cur = m.group("cur") or m.group("pre")
    if not cur:
        if not m.group("sym"):
            return "WARN", "no currency: %s has neither a code nor a symbol" % raw, None, amount
        cur, shared = SYMBOLS[m.group("sym")]
        if shared:
            return "WARN", "a symbol like %s is shared by many currencies: assumed %s" % (m.group("sym"), cur), cur, amount
    if cur not in MINOR:
        return "WARN", "ISO 4217 code %s is not known here; codes change when currencies are redenominated" % cur, cur, amount
    places = MINOR[cur]
    decimals = len(raw.split(".")[1]) if "." in raw else 0
    if decimals > places:
        q = Decimal(1).scaleb(-places)
        even, up = amount.quantize(q, ROUND_HALF_EVEN), amount.quantize(q, ROUND_HALF_UP)
        if even != up:
            return "FIXABLE", "rounding rules (half-even vs half-up) change totals: %s %s is %s half-even, %s half-up" % (raw, cur, even, up), cur, amount
        if places == 0:
            return "WARN", "currencies have different minor units: %s has none, found %d decimal%s" % (cur, decimals, "" if decimals == 1 else "s"), cur, amount
        return "FIXABLE", "%s allows %d decimals, found %d: round to %s" % (cur, places, decimals, even), cur, amount
    return "OK", "%s %s (%d minor digit%s)" % (raw.replace(",", ""), cur, places, "" if places == 1 else "s"), cur, amount


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    first, stop, quiet, as_json, stdin = None, False, False, False, False
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--first":
            i += 1
            if i >= len(argv) or not argv[i].isdigit() or int(argv[i]) < 1:
                print("cujep: --first needs a positive integer", file=sys.stderr)
                return 2
            first = int(argv[i])
        elif a == "--stop":
            stop = True
        elif a == "--no-output":
            quiet = True
        elif a == "--json":
            as_json = True
        elif a in ("--from-stdin", "-"):
            stdin = True
        elif a.startswith("--"):
            print("cujep: unknown option " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: cujep FILE", file=sys.stderr)
        return 2
    try:
        fh = sys.stdin if stdin else open(files[0], encoding="utf-8")
    except OSError:
        print("cujep: cannot read " + files[0], file=sys.stderr)
        return 2
    findings, ranges, n, failed = [], {}, 0, False
    try:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            n += 1
            if first and n > first:
                break
            level, msg, cur, amount = check(line)
            findings.append({"amount": n, "level": level, "message": msg})
            if cur and amount is not None:
                lo, hi, c = ranges.get(cur, (amount, amount, 0))
                ranges[cur] = (min(lo, amount), max(hi, amount), c + 1)
            if level != "OK":
                failed = True
                if stop:
                    break
    except UnicodeDecodeError:
        print("cujep: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    for cur, (lo, hi, c) in sorted(ranges.items()):
        findings.append({"amount": "range", "level": "OK", "message": "price range %s: %s to %s over %d amount%s" % (cur, lo, hi, c, "" if c == 1 else "s")})
    if not quiet:
        if as_json:
            print(json.dumps(findings, indent=2))
        else:
            for f in findings:
                print("[%s] cujep amount=%s %s" % (f["level"], f["amount"], f["message"]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
