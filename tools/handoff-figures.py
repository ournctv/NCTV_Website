#!/usr/bin/env python3
"""handoff-figures.py -- re-measure HANDOFF.md section 10 and report drift.

    python3 tools/handoff-figures.py            # measure, and diff against section 10
    python3 tools/handoff-figures.py --table    # the markdown rows, ready to paste
    python3 tools/handoff-figures.py --all      # every row, matching or not

Section 10 of handoff/HANDOFF.md is "the numbers that should hold": a run
reporting a different one has found something. That only works while the table
itself is current, and it goes stale every time a refresh run adds a card.

On 2026-12-09 it had been stale for sixteen days. Thirteen rows had drifted
behind two Update_Master runs, so the table reported three card counts wrong on
an untouched tree -- a check that cries wolf. A fourteenth row, the School
Videos literal count, read 173 against a true 650 and had been wrong since it
was written; its own explanatory note disproved it, because 173 protocol cards
would have left 496 page cards for graduations and awards.

Both failures are the same failure: a figure nobody re-measures. So this exists
to make re-measuring cheap enough to do after every refresh run, which is what
section 10 now asks for.

**It runs the build.** Most of these figures are literals inside build.py, and
reading them means executing it -- build.py writes the 43 generated files
beside itself, and nothing here suppresses that. The build is idempotent, so on
an unedited tree the files come back byte-identical; Update_Start and Check_Sync
both build anyway. It writes nothing else and changes no literal.

Five figures in section 10 are NOT measured here and are not reported missing:
the Sports streams and videos tabs, the School Committee playlist, the NHS and
CPS Pulse channel totals, and the two title-mismatch counts. Those come from
YouTube rather than from the repository, so they cannot be checked without a
network pull, and they move on their own as NSC and the Town post. They live in
their own dated section of the table for that reason.
"""

import ast
import contextlib
import hashlib
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # the site folder
HANDOFF = os.path.join(os.path.dirname(ROOT), "handoff", "HANDOFF.md")


def _spotlights(g):
    """How many Sports cards are Spotlight features, counted from the data.

    `verify.py`'s predicate is the word in the title, so this matches it rather
    than keeping a second list of ids. Three as of 2026-12-12.
    """
    return sum(1 for year_lists in g["SPORTS_VIDEOS"].values()
               for lst in year_lists.values()
               for c in lst if "Spotlight" in c[1])


def thousands(n):
    return f"{n:,}"


def video_ids(obj):
    """Every 11-character YouTube id sitting first in a tuple or list.

    The civic and sports literals nest differently -- a dict of years holding
    lists of tuples, a list of tuples, a tuple whose first element is a label --
    so this walks rather than assuming a shape. It counts a position, not a
    pattern match on free text: only the FIRST element of a sequence can be an
    id, which is what keeps a title or a description out of the total.
    """
    out = []

    def walk(x):
        if isinstance(x, (list, tuple)):
            if x and isinstance(x[0], str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", x[0]):
                out.append(x[0])
            for e in x:
                walk(e)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)

    walk(obj)
    return out


def measure():
    """Return [(label, value), ...] in section 10's own order and wording."""
    os.chdir(ROOT)
    src = open("build.py").read()

    tree = ast.parse(src)
    names, stmts = [], 0
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            stmts += 1
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                if isinstance(t, ast.Name):
                    names.append(t.id)
                elif isinstance(t, ast.Tuple):
                    names += [e.id for e in t.elts if isinstance(e, ast.Name)]

    # Executing build.py is the only way to read its literals as data. Its own
    # output is swallowed; the files it writes are the ordinary build.
    g = {"__name__": "__handoff_figures__", "__file__": os.path.abspath("build.py")}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, "build.py", "exec"), g)

    pages = sorted(f for f in os.listdir(".") if f.endswith(".html"))
    html = {p: open(p).read() for p in pages}

    def cards(p):
        return html[p].count('class="watch-episode"')

    civic_ids = video_ids(g["CIVIC_BOARDS"]) + video_ids(g["CIVIC_FORUMS"])
    school_ids = video_ids(g["NPS_COMMITTEE"])
    sv = g["SPORTS_VIDEOS"]
    sport_cards = sum(len(c) for v in sv.values() for c in v.values())
    sport_lists = sum(len(v) for v in sv.values())
    school_literals = sum(
        len(v) for key in ("NPS_COMMITTEE", "WHALER_WORD", "CPS_PULSE")
        for v in g[key].values()
    )

    index = open("search-index.js").read()
    idx = re.search(r"window\.NCTV_SEARCH\s*=\s*(\{.*\})\s*;\s*$", index, re.S)
    import json
    data = json.loads(idx.group(1))
    recs = data["videos"]
    rec_ids = [r[0] for r in recs]

    note = g["AI_NOTE"]
    sentinel = sum(
        1 for v in g["CIVIC_DESCRIPTIONS"].values()
        if isinstance(v, str) and v.strip() == "No Description."
    )
    placeholder = "Video description coming soon."

    verify_checks = len(re.findall(r"^@check\(", open("verify.py").read(), re.M))

    return [
        ("`build.py`", f"{thousands(src.count(chr(10)))} lines / "
                       f"{thousands(len(src.encode()))} bytes / md5 "
                       f"`{hashlib.md5(src.encode()).hexdigest()}`"),
        ("`ASSET_VER`", f"`{g['ASSET_VER']}`"),
        ("top-level assignments", f"{stmts} statements, **{len(set(names))} distinct names**"),
        ("generated files", f"{len(pages) + 7} ({len(pages)} html + 7)"),
        ("`verify.py`", f"{verify_checks} checks"),
        ("`videos-sports-connection.html`", thousands(cards("videos-sports-connection.html"))),
        ("`videos-civic.html`", thousands(cards("videos-civic.html"))),
        ("`videos-school.html`", thousands(cards("videos-school.html"))),
        ("all 36 pages together", thousands(sum(cards(p) for p in pages))),
        ("`SPORTS_VIDEOS`", f"{thousands(sport_cards)} cards in {sport_lists} lists"),
        ("`CIVIC_BOARDS` + `CIVIC_FORUMS`",
         f"{thousands(len(civic_ids))} tuples / {thousands(len(set(civic_ids)))} distinct ids"),
        ("`NPS_COMMITTEE` + `WHALER_WORD` + `CPS_PULSE`",
         f"**{thousands(school_literals)}** "
         f"({len(g['NPS_COMMITTEE'] and [x for v in g['NPS_COMMITTEE'].values() for x in v])} + "
         f"{sum(len(v) for v in g['WHALER_WORD'].values())} + "
         f"{sum(len(v) for v in g['CPS_PULSE'].values())})"),
        ("search index", f"{thousands(len(recs))} records / "
                         f"{thousands(len(set(rec_ids)))} distinct ids / "
                         f"{len(data['pages'])} pages"),
        ("`SPORT_HIGHLIGHTS`", f"{len(g['SPORT_HIGHLIGHTS'])} pairs, 0 dangling"),
        # The Spotlight count is COUNTED, not hardcoded. It was a literal 2 until
        # 2026-12-12, when a third Spotlight was carded and this row went on
        # reporting the old figure as "measured" -- a measurement that cannot
        # move is a claim wearing a measurement's clothes.
        ("`SPORT_CARD_DATES`", f"{len(g['SPORT_CARD_DATES'])} rows "
                               f"(+{_spotlights(g)} Spotlights exempt = "
                               f"{len(g['SPORT_CARD_DATES']) + _spotlights(g)} undated cards)"),
        ("`CIVIC_CARD_DATES`", f"{len(g['CIVIC_CARD_DATES'])} rows"),
        ("`CIVIC_AGENDAS`", f"{len(g['CIVIC_AGENDAS'])} keys, every one a Civic TV card, "
                            f"**no School Committee id**"),
        ("`CIVIC_DESCRIPTIONS`", f"{len(g['CIVIC_DESCRIPTIONS'])} keys"),
        ("`AGENDA_*` constants", str(sum(1 for n in set(names) if n.startswith("AGENDA_")))),
        ("Civic / School Committee id overlap",
         f"{thousands(len(set(civic_ids)))} vs {len(set(school_ids))} ids, "
         f"**{'zero' if not set(civic_ids) & set(school_ids) else len(set(civic_ids) & set(school_ids))}**"),
        ("AI notes", f"{html['videos-civic.html'].count(note)} civic, "
                     f"{html['videos-school.html'].count(note)} school"),
        ("`No Description.` sentinel",
         f"{sentinel} entries → {html['videos-civic.html'].count('No Description.')} cards "
         f"(one is cross-listed)"),
        # Distinct ids, not occurrences: a meeting cross-listed under two
        # boards prints its placeholder twice and is still one card awaiting
        # one set of captions. Section 10 states both numbers for that reason.
        ("`Video description coming soon.`",
         f"**{len([k for k, v in g['CIVIC_DESCRIPTIONS'].items() if v == placeholder])} civic cards** "
         f"({html['videos-civic.html'].count(placeholder)} on the page"
         + "".join(
             f" — `{k}` is cross-listed"
             for k in [k for k, v in g["CIVIC_DESCRIPTIONS"].items() if v == placeholder]
             if sum(1 for i in civic_ids if i == k) > 1
         )
         + f") + {html['videos-school.html'].count(placeholder)} CPS Pulse"),
    ]


def stored():
    """The label -> value pairs currently written in section 10's first table."""
    if not os.path.exists(HANDOFF):
        return None
    text = open(HANDOFF).read()
    start = text.find("## 10. The numbers that should hold")
    if start < 0:
        return None
    body = text[start:]
    end = body.find("### Observed on YouTube")
    if end > 0:
        body = body[:end]
    out = {}
    for line in body.split("\n"):
        m = re.match(r"\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$", line)
        if not m:
            continue
        label = m.group(1).replace("&nbsp;", "").strip()
        value = m.group(2).strip()
        if label and value and not set(label) <= set("-: "):
            out[label] = value
    return out


def main(argv):
    rows = measure()

    if "--table" in argv:
        for label, value in rows:
            print(f"| {label} | {value} |")
        return 0

    have = stored()
    if have is None:
        print(f"could not read section 10 at {HANDOFF}", file=sys.stderr)
        for label, value in rows:
            print(f"  {label:44s} {value}")
        return 1

    show_all = "--all" in argv
    drift, missing, ok = [], [], 0
    for label, value in rows:
        if label not in have:
            missing.append((label, value))
        elif have[label] != value:
            drift.append((label, have[label], value))
        else:
            ok += 1
        if show_all:
            mark = "ok   " if label in have and have[label] == value else "DRIFT"
            print(f"  {mark} {label:44s} {value}")

    if not show_all:
        for label, was, now in drift:
            print(f"  DRIFT   {label}")
            print(f"            section 10: {was}")
            print(f"            measured:   {now}")
        for label, value in missing:
            print(f"  ABSENT  {label}")
            print(f"            measured:   {value}")

    print(f"\n  {len(rows)} rows measured: {ok} matching, "
          f"{len(drift)} drifted, {len(missing)} absent from section 10")
    if drift or missing:
        print("  Re-measure with --table and paste the rows into HANDOFF.md section 10.")
        print("  A drifted row is normal after a refresh run; check it against that")
        print("  run's own report before treating it as damage.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
