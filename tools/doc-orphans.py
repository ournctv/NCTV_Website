#!/usr/bin/env python3
"""doc-orphans.py -- find docs that describe something the site no longer uses.

    python3 tools/doc-orphans.py            # findings only
    python3 tools/doc-orphans.py --all      # findings plus the acknowledged ones

The other half of Check_Sync's "claims this protocol's own actions falsify".
That check, as it is actually run, is driven by FIGURES: you grep for the
numbers the session moved. A removed feature moves no number. On 2026-12-15 the
New Moon sponsor banner and flyer came off the page for the tiered wall, and
CLAUDE.md went on saying "Both festival pages carry one ... 2026-top-sponsors.webp
on New Moon" and "Each festival page also closes with a 2026 Sponsors flyer".
Neither sentence contains a digit, so the figure-driven pass could not see them,
and no Check_Sync had ever caught a stale prose claim. Both survived until
2026-12-16, when writing the wall's own CLAUDE.md section ran into the
contradiction.

So this asks the question the other way round: not "is this number still right"
but "is this THING still used, and do the docs know?"

WHAT COUNTS AS DORMANT, in three kinds. An asset in assets/ that no built page,
and neither styles.css nor site.js nor search.js, refers to. A function defined
at the top level of build.py that nothing calls. And an assets/ path the docs
name that is not on disk at all -- the sponsor FLYER was that third kind, having
been moved to image-originals/superseded/, so the first two passes could not see
it either. All three are ordinary here, since this project deliberately keeps
superseded code and artwork rather than deleting it, so dormancy is not the
finding. The finding is a doc paragraph that names a dormant thing WITHOUT
saying it is dormant.

A DOCUMENTED PLACEHOLDER IS NOT A MISSING FILE. The tool docs here write their
arguments in capitals -- assets/SLUG-poster.webp, assets/STEM.webp -- so a name
carrying a run of two or more capitals is skipped. Without that the third pass
reports three command synopses as broken asset references.

THE DOCS ACKNOWLEDGE THEMSELVES, which is what keeps this from condemning
everything. CLAUDE.md says seagull-camera.webp "is now unreferenced; it was left
in place rather than deleted" -- that paragraph is correct and must not be
reported. A paragraph carrying none of that vocabulary near the name is the one
to read.

TWO SCOPE RULES, both borrowed from the figures half:
  * A RUN-REPORT is a dated record of what was true on its day, so those files
    are skipped, as are DECISIONS.md and this file's own prose.
  * The unit is the PARAGRAPH, never the line. A corrected passage still
    contains the words it corrects.

It is advisory. Read every finding by hand -- a hit can be a legitimate mention
in a historical sentence, which is why --all shows the adjudication too.
"""

import glob
import os
import re
import sys

ACK = (
    "unreferenced", "no longer", "left in place", "not deleted", "never deleted",
    "uncalled", "came off", "still defined", "superseded", "retired", "dormant",
    "unused", "aged out", "expired", "is kept", "are kept", "was kept",
    "kept for", "kept rather", "removed", "deleted", "replaced", "until",
    "nothing uses it", "nothing else does", "no page uses",
)

SKIP = re.compile(r"(^|/)(RUN-REPORT-.*|DECISIONS)\.md$")


def live_assets():
    """Basenames anything the browser loads actually asks for."""
    live = set()
    for page in glob.glob("*.html"):
        text = open(page, encoding="utf-8").read()
        for attr in re.findall(r'(?:src|href|srcset|content)="([^"]+)"', text):
            for part in attr.split(","):
                part = part.strip()
                if not part:
                    continue
                url = part.split()[0]
                if "assets/" in url:
                    live.add(os.path.basename(url.split("?")[0]))
    for hand in ("styles.css", "site.js", "search.js"):
        if os.path.exists(hand):
            for name in re.findall(r"assets/([A-Za-z0-9_.()-]+)",
                                   open(hand, encoding="utf-8").read()):
                live.add(name.split("?")[0])
    return live


def dormant_names():
    """(name, kind) for every asset and build.py function nothing uses."""
    out = []
    live = live_assets()
    for path in sorted(glob.glob("assets/*")):
        if os.path.isfile(path):
            base = os.path.basename(path)
            if base not in live:
                out.append((base, "asset"))
    src = open("build.py", encoding="utf-8").read()
    for fn in sorted(set(re.findall(r"^def (\w+)\(", src, re.M))):
        # its own definition is one occurrence; a call site would be a second
        if len(re.findall(r"\b%s\s*\(" % re.escape(fn), src)) < 2:
            out.append((fn, "function"))
    return out


PLACEHOLDER = re.compile(r"[A-Z]{2,}")


def missing_assets(docs):
    """assets/ paths the docs name that are not on disk."""
    out = set()
    for path in docs:
        for name in re.findall(
                r"assets/([A-Za-z0-9_.()-]+\.(?:webp|jpg|png|svg|js|css|ico))",
                open(path, encoding="utf-8").read()):
            if PLACEHOLDER.search(name):
                continue
            if not os.path.exists(os.path.join("assets", name)):
                out.add(name)
    return [(n, "missing asset") for n in sorted(out)]


def paragraphs(text):
    """(first line number, body) for each blank-line-separated block."""
    out, line, buf, start = [], 1, [], 1
    for raw in text.split("\n"):
        if raw.strip() == "":
            if buf:
                out.append((start, "\n".join(buf)))
                buf = []
            start = line + 1
        else:
            if not buf:
                start = line
            buf.append(raw)
        line += 1
    if buf:
        out.append((start, "\n".join(buf)))
    return out


def main():
    show_all = "--all" in sys.argv
    docs = ["CLAUDE.md"] + sorted(glob.glob("../handoff/*.md")) \
                         + sorted(glob.glob("../handoff/memory/*.md"))
    docs = [d for d in docs if not SKIP.search(d)]

    findings, acknowledged = [], []
    for name, kind in dormant_names() + missing_assets(docs):
        # A function needs a word boundary: `_group(` is a substring of
        # `program_group(`, which reported two live paragraphs on 2026-12-16.
        if kind == "asset":
            probe = lambda para, n=name: n in para
        else:
            rx = re.compile(r"(?<![\w.])%s\s*\(" % re.escape(name))
            probe = lambda para, r=rx: bool(r.search(para))
        for path in docs:
            for lineno, para in paragraphs(open(path, encoding="utf-8").read()):
                if not probe(para):
                    continue
                low = para.lower()
                (acknowledged if any(a in low for a in ACK) else findings) \
                    .append((path, lineno, name, kind, para))

    for path, lineno, name, kind, para in findings:
        first = para.split("\n")[0].strip()
        print("  FINDING  %s is a dormant %s" % (name, kind))
        print("           %s:%d" % (path, lineno))
        print("           %s" % (first[:96] + ("..." if len(first) > 96 else "")))
        print()
    if show_all:
        for path, lineno, name, kind, _ in acknowledged:
            print("  ok       %-36s %s:%d" % (name, path, lineno))
        print()
    print("  %d dormant names named in the docs: %d acknowledged, %d to read"
          % (len(findings) + len(acknowledged), len(acknowledged), len(findings)))
    if findings:
        print("  A finding is a paragraph that describes something the site no")
        print("  longer uses, without saying so. Read it; a historical mention")
        print("  is fine, a live claim is not.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
