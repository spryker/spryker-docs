#!/usr/bin/env python3
"""Apply path-scoped rules to documentation pages.

    _scripts/page_rules_checker/page_rules_checker.py            # files changed vs master
    _scripts/page_rules_checker/page_rules_checker.py --all      # whole docs tree
    _scripts/page_rules_checker/page_rules_checker.py docs/a.md  # named files
    _scripts/page_rules_checker/page_rules_checker.py --selftest # verify the rules still fire

A page is checked only against the rules that PAGE_RULES maps to its path.
Pages that match no pattern are skipped.

Rules:
  last-updated-in-future     last_updated is later than today
  last-updated-unparsable    last_updated is missing or is not a date

Exit status is 1 when there are findings.
"""

import argparse
import datetime
import fnmatch
import os
import re
import subprocess
import sys

DOCS = "docs"
FRONT_MATTER = re.compile(r"\A---\n(?P<fm>.*?)\n---\n", re.DOTALL)
LAST_UPDATED = re.compile(r"^last_updated:[ \t]*(?P<value>.*?)[ \t]*$", re.MULTILINE)

# Which rules apply where. Patterns are fnmatch globs on the repository-relative
# path; '*' also matches '/'. A page collects the rules of every pattern it matches.
PAGE_RULES = [
    ("docs/about/all/releases/release-notes-*.md", ["last-updated-in-future"]),
]

# Every spelling found in the tree: "Jun", "June", "Sept", "Sep."
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DATE_WORDS = re.compile(r"^(?P<month>[A-Za-z]+)\.? (?P<day>\d{1,2}),? (?P<year>\d{4})$")
DATE_ISO = re.compile(r"^(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})$")


def latest_today():
    """The latest calendar date anywhere on Earth (UTC+14).

    An author in Europe or Asia can be a day ahead of the UTC runner. Comparing
    against UTC would fail a date that is correct for the author.
    """
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=14)).date()


def parse_date(value):
    value = value.strip().strip("'\"")
    m = DATE_ISO.match(value)
    if m:
        month = int(m["month"])
    else:
        m = DATE_WORDS.match(value)
        if not m:
            return None
        month = MONTHS.get(m["month"][:3].lower())
        if month is None:
            return None
    try:
        return datetime.date(int(m["year"]), month, int(m["day"]))
    except ValueError:
        return None


def front_matter_field(text, regex):
    """Return (value, line) of a front-matter field, or (None, 1)."""
    fm = FRONT_MATTER.match(text)
    if not fm:
        return None, 1
    m = regex.search(fm["fm"])
    if not m:
        return None, 1
    # +2: the opening '---' is line 1, and the front matter starts on line 2
    return m["value"], fm["fm"].count("\n", 0, m.start()) + 2


# ---------------------------------------------------------------------------
# Rules. Each takes (text, today) and returns a list of (line, code, message).
# To add a rule: write the function, register it in RULES, map it in PAGE_RULES,
# and add a firing sample and a near-miss sample to SELFTEST.
# ---------------------------------------------------------------------------

def rule_last_updated_in_future(text, today):
    value, line = front_matter_field(text, LAST_UPDATED)
    if value is None:
        return [(line, "last-updated-unparsable", "no last_updated in the front matter")]
    date = parse_date(value)
    if date is None:
        return [(line, "last-updated-unparsable", f"cannot read last_updated: {value!r}")]
    if date > today:
        return [(line, "last-updated-in-future",
                 f"last_updated {value!r} is after today ({today:%b %-d, %Y})")]
    return []


RULES = {
    "last-updated-in-future": rule_last_updated_in_future,
}


def rules_for(path):
    names = []
    for pattern, rule_names in PAGE_RULES:
        if fnmatch.fnmatchcase(path, pattern):
            names += [n for n in rule_names if n not in names]
    return names


def check(path, text, today, findings):
    for name in rules_for(path):
        for line, code, msg in RULES[name](text, today):
            findings.append((path, line, code, msg))


def is_page(path):
    return path.endswith(".md") and path.startswith(DOCS + os.sep) and os.path.isfile(path)


def all_docs():
    return sorted(
        os.path.join(r, f) for r, _, fs in os.walk(DOCS) for f in fs if f.endswith(".md")
    )


def changed_files():
    out = []
    for args in (["git", "diff", "--name-only", "master...HEAD"], ["git", "diff", "--name-only"]):
        res = subprocess.run(args, capture_output=True, text=True)
        out += res.stdout.split()
    return sorted({f for f in out if is_page(f)})


# (expected codes, path, sample). The path decides which rules apply.
SELFTEST_TODAY = datetime.date(2026, 12, 21)
RN = "docs/about/all/releases/release-notes-202612.0.md"
SELFTEST = [
    ({"last-updated-in-future"}, RN, "---\ntitle: T\nlast_updated: December 22, 2026\n---\n"),
    ({"last-updated-in-future"}, RN, "---\ntitle: T\nlast_updated: Jan 1, 2027\n---\n"),
    ({"last-updated-in-future"}, RN, "---\nlast_updated: Sept 1, 2027\n---\n"),
    ({"last-updated-in-future"}, RN, "---\nlast_updated: 2026-12-22\n---\n"),
    ({"last-updated-unparsable"}, RN, "---\nlast_updated: soon\n---\n"),
    ({"last-updated-unparsable"}, RN, "---\nlast_updated: Feb 30, 2026\n---\n"),
    ({"last-updated-unparsable"}, RN, "---\ntitle: T\n---\n"),
    # near misses: must stay silent
    (set(), RN, "---\ntitle: T\nlast_updated: December 21, 2026\n---\n"),
    (set(), RN, "---\nlast_updated: Dec 17, 2026\n---\n"),
    (set(), RN, "---\nlast_updated: 'Jun 5, 2025'\n---\n"),
    (set(), RN, "---\nlast_updated: Nov 4, 2026\n---\n\nBody says last_updated: Jan 1, 2099\n"),
    # pages outside the release notes are not in scope
    (set(), "docs/about/all/releases/releases-archive.md", "---\nlast_updated: Jan 1, 2099\n---\n"),
    (set(), "docs/about/all/releases/security-releases/security-release-notes-202302.0.md",
     "---\nlast_updated: Jan 1, 2099\n---\n"),
]


def selftest():
    failures = 0
    for expected, path, sample in SELFTEST:
        findings = []
        check(path, sample, SELFTEST_TODAY, findings)
        got = {code for _, _, code, _ in findings}
        if got != expected:
            failures += 1
            print(f"FAIL {path} {sample!r}: expected {sorted(expected) or 'nothing'}, "
                  f"got {sorted(got) or 'nothing'}")
    # every rule mapped in PAGE_RULES must exist
    for pattern, names in PAGE_RULES:
        for name in names:
            if name not in RULES:
                failures += 1
                print(f"FAIL PAGE_RULES: {pattern} maps unknown rule {name!r}")
    # the scope pattern must still match real pages
    for pattern, _ in PAGE_RULES:
        if not any(fnmatch.fnmatchcase(p, pattern) for p in all_docs()):
            failures += 1
            print(f"FAIL PAGE_RULES: {pattern} matches no page in {DOCS}/")
    total = len(SELFTEST) + 2
    print(f"selftest: {total - failures}/{total} checks passed" if not failures
          else f"selftest: {failures} failure(s)")
    return 1 if failures else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--today", type=datetime.date.fromisoformat,
                    help="compare against this date (YYYY-MM-DD) instead of the latest date on Earth")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    today = args.today or latest_today()
    targets = all_docs() if args.all else ([p for p in args.paths if is_page(p)] if args.paths
                                           else changed_files())
    targets = [p for p in targets if rules_for(p)]
    if not targets:
        print("page rules: no changed page is in the scope of a rule")
        return 0

    findings = []
    for path in targets:
        check(path, open(path, encoding="utf-8", errors="replace").read(), today, findings)

    for path, line, code, msg in sorted(findings):
        print(f"{path}:{line}: [{code}] {msg}")
    if findings:
        print(f"\npage rules: {len(findings)} finding(s) in {len(targets)} file(s)")
        return 1
    print(f"page rules: {len(targets)} file(s) checked, no findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
