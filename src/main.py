"""ruriq: bidi lint.

Finds invisible bidirectional control characters in text, one string per line.

>>> check("plain text")
('ok', 'no bidi controls', 'plain text')
>>> check("a\\u202eb\\u202cc")[0]
'fix'
>>> check("a\\u202eb")[0]
'warn'
>>> check("\\u05e9\\u05dc\\u05d5\\u05dd abc")[1]
'mixed direction: 4 right-to-left and 3 left-to-right letters'
>>> check("x\\u2069")[0]
'warn'
>>> run([])
2
"""
import json
import sys
import unicodedata

VERSION = "0.3.6"

OPEN = {"‪": "‬", "‫": "‬", "‭": "‬", "‮": "‬",
        "⁦": "⁩", "⁧": "⁩", "⁨": "⁩"}
CLOSE = ("‬", "⁩")
CONTROLS = set(OPEN) | set(CLOSE)


def name(c):
    return "U+%04X" % ord(c)


def check(s):
    """Return (status, note, fixed_text) for one string."""
    stack, problems = [], []
    for c in s:
        if c in OPEN:
            stack.append(OPEN[c])
        elif c in CLOSE:
            if stack and stack[-1] == c:
                stack.pop()
            else:
                problems.append("%s closes nothing" % name(c))
    problems += ["unclosed control, expected %s" % name(c) for c in stack]
    if problems:
        return "warn", "unbalanced bidi controls: " + "; ".join(problems), s
    found = sorted({name(c) for c in s if c in CONTROLS})
    if found:
        fixed = "".join(c for c in s if c not in CONTROLS)
        return "fix", "invisible bidi controls can reorder displayed text: " + ", ".join(found), fixed
    cats = [unicodedata.bidirectional(c) for c in s]
    rtl = sum(c in ("R", "AL") for c in cats)
    ltr = sum(c == "L" for c in cats)
    if rtl and ltr:
        return "ok", "mixed direction: %d right-to-left and %d left-to-right letters" % (rtl, ltr), s
    return "ok", "no bidi controls", s


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    quiet = fix = stdin = strict = as_json = False
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--quiet":
            quiet = True
        elif a == "--fix":
            fix = True
        elif a == "--strict":
            strict = True
        elif a in ("--stdin", "-"):
            stdin = True
        elif a == "--report":
            if i + 1 < len(argv) and argv[i + 1] == "json":
                as_json = True
                i += 1
        elif a.startswith("--"):
            print("ruriq: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: ruriq FILE", file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if stdin else open(files[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        print("ruriq: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    code, out = 0, []
    for n, line in enumerate([l for l in text.splitlines() if l.strip()], 1):
        status, note, fixed = check(line)
        out.append(fixed)
        if not quiet:
            print(json.dumps({"string": n, "status": status, "note": note}) if as_json
                  else "ruriq: string %d: %s - %s" % (n, status, note))
        if status in ("fix", "warn"):
            code = 1
            if strict:
                break
    if fix:
        data = "".join(l + "\n" for l in out)
        if stdin:
            sys.stdout.write(data)
        else:
            with open(files[0] + ".fixed", "w", encoding="utf-8") as f:
                f.write(data)
    return code


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
