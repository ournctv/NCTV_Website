#!/usr/bin/env python3
"""Fail when a dated ruling is recorded in the live docs but not in DECISIONS.md.

Why this exists
---------------
On 2026-12-11 three of Frank's rulings were written into PROTOCOLS.md, CLAUDE.md
and four memory files, and into DECISIONS.md not at all. Update_Start caught it
the next morning only because a human happened to look. Four older dates turned
out to be missing the same way -- 10-29, 11-08, 12-07 and 12-09 -- so the drift
was three weeks deep, not one day.

DECISIONS.md is the file a later session checks a date against ("check a date
before trusting a rule", PROTOCOLS section 8). A rule whose decision date is not
in it still works, but nobody can tell when it was decided, what it replaced, or
whether a later instruction reversed it -- and this project reverses decisions
often enough that the question is a real one.

What it checks
--------------
Every `2026-MM-DD` in the live docs that is ATTRIBUTED to a decision -- "Frank
asked", "Frank's rule of", "at the site owner's request", "(Frank, DATE)" and
the like -- must have an entry in DECISIONS.md, written either as
`**MM-DD -- headline.**` or as a `## MM-DD -- headline` heading. Both forms are
in the file; the entry's shape is not the thing being checked.

A bare date is NOT enough to trigger it. "measured 2026-12-09" and "the block
was 40 on 2026-12-07" are observations, not decisions, and demanding an entry
for those would make the check cry wolf and be switched off. Measured on
2026-12-12: the attribution trigger found 15 dates and flagged 4, all 4 real;
the bare-date trigger would have flagged 5, one of which was an observation.

Usage: python3 tools/decisions-parity.py [--verbose]
Exits 1 if any attributed date has no entry.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
HANDOFF = os.path.join(os.path.dirname(SITE), "handoff")

DECISIONS = os.path.join(HANDOFF, "DECISIONS.md")
SOURCES = [
    os.path.join(SITE, "CLAUDE.md"),
    os.path.join(HANDOFF, "PROTOCOLS.md"),
    os.path.join(HANDOFF, "HANDOFF.md"),
]
# Every memory file too: a protocol's own memory is where its rules live.
MEM = os.path.join(HANDOFF, "memory")
if os.path.isdir(MEM):
    SOURCES += [os.path.join(MEM, f) for f in sorted(os.listdir(MEM))
                if f.endswith(".md") and f != "MEMORY.md"]

# frank-instructions-verbatim.txt is deliberately NOT a source: it is a record
# of what Frank typed, not an assertion about what was decided, and it stops at
# 2026-11-23 by design.

ATTRIB = re.compile(
    r"(?:"
    r"Frank(?:'s|&rsquo;s)?\s+(?:own\s+)?"
    r"(?:request|rule|ruling|choice|instruction|wording|answer|order|decision)s?"
    # "of", "on" or a bare comma: all three forms are in the docs already, and
    # the comma form is how this check's OWN ruling was written, which it then
    # failed to see on the day it was added. Widened the same hour.
    r"\s*(?:of|on|,)\s+"
    r"|Frank\s+(?:asked|set|added|moved|chose|ruled|confirmed|decided|settled|swapped"
    r"|renamed|withdrew|replaced|found|wanted|supplied|agreed|reversed|told|said)"
    r"[^.\n]{0,100}?"
    r"|at\s+(?:Frank|the\s+site\s+owner)(?:'s|&rsquo;s)\s+"
    r"(?:request|instruction|direction)[^.\n]{0,60}?"
    r"|\(Frank,\s*|Frank,\s+|&mdash;\s*Frank,\s*"
    r")"
    r"2026-(\d{2})-(\d{2})")

FENCE = re.compile(r"^```")


def strip_fences(text):
    """Drop fenced code blocks: a command example is not a ruling."""
    out, inside = [], False
    for line in text.split("\n"):
        if FENCE.match(line.strip()):
            inside = not inside
            out.append("")
            continue
        out.append("" if inside else line)
    return "\n".join(out)


def main():
    verbose = "--verbose" in sys.argv
    with open(DECISIONS, encoding="utf-8") as fh:
        dec = fh.read()
    # Two entry forms are in the file and both count: the dominant
    # `**MM-DD -- headline.**` and the `## MM-DD -- headline` heading that the
    # 12-18 entries use. Matching only the first reported 12-19 as unrecorded on
    # 2026-12-19 when its entry was written as a heading -- a false alarm about
    # presentation, which is the fastest way to get a check switched off.
    have = set(re.findall(r"^(?:\*\*|## )(\d{2})-(\d{2}) ", dec, re.M))

    found = {}
    for path in SOURCES:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            body = strip_fences(fh.read())
        for m in ATTRIB.finditer(body):
            key = (m.group(1), m.group(2))
            found.setdefault(key, set()).add(os.path.basename(path))

    missing = sorted(d for d in found if d not in have)

    print("DECISIONS.md holds %d dated entries." % len(have))
    print("The live docs attribute rulings to %d dates." % len(found))
    if verbose:
        for d in sorted(found):
            mark = " " if d in have else "!"
            print("  %s 2026-%s-%s  %s" % (mark, d[0], d[1],
                                           ", ".join(sorted(found[d]))))
    if not missing:
        print("All attributed ruling dates have an entry. OK")
        return 0

    print("")
    print("%d ruling date(s) have NO entry in DECISIONS.md:" % len(missing))
    for mo, da in missing:
        print("  2026-%s-%s  cited in: %s"
              % (mo, da, ", ".join(sorted(found[(mo, da)]))))
    print("")
    print("Write each one up in DECISIONS.md, in its month's section, in date")
    print("order, as **MM-DD " + u"—" + " headline.** (a `## MM-DD` heading also")
    print("counts). Say what was decided, quote Frank's")
    print("own words where they are the point, and name what it replaced or")
    print("reversed. Do not satisfy this check with a stub: a date with no")
    print("reasoning behind it is worse than an absent one, because the next")
    print("reader takes it for a considered record.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
