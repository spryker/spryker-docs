# Run the page rules checker

Applies rules to pages by path. A rule applies only to the pages that match its path pattern. Pages that match no pattern are skipped.

## Usage

```bash
_scripts/page_rules_checker/page_rules_checker.py                     # files changed vs master (default)
_scripts/page_rules_checker/page_rules_checker.py --all               # whole docs tree
_scripts/page_rules_checker/page_rules_checker.py docs/a.md           # named files
_scripts/page_rules_checker/page_rules_checker.py --selftest          # verify the rules themselves still fire
_scripts/page_rules_checker/page_rules_checker.py --all --today 2026-12-16  # compare against a fixed date
```

Requires python3 only. Exit status is 1 when there are findings. CI runs the checker in the `Page checks` job of `.github/workflows/page_checks.yml` on the pages that a pull request changes.

## Rules

| Code | Scope | Meaning |
|---|---|---|
| `last-updated-in-future` | `docs/about/all/releases/release-notes-*.md` | `last_updated` is later than today |
| `last-updated-unparsable` | Same as `last-updated-in-future` | `last_updated` is missing, or the checker cannot read it as a date |

"Today" is the latest calendar date anywhere on Earth (UTC+14). An author in Europe or Asia can be one day ahead of the UTC runner, so a comparison with the UTC date fails a correct date.

The checker reads `Dec 17, 2026`, `December 17, 2026`, `Sept 1, 2026`, and `2026-12-17`.

## Add a rule

1. Write a function `rule_<name>(text, today)` that returns a list of `(line, code, message)`.
2. Register the function in `RULES`.
3. Map the rule to one or more path patterns in `PAGE_RULES`. Patterns are `fnmatch` globs, and `*` also matches `/`.
4. Add a sample that must fire and a near-miss sample that must stay silent to `SELFTEST`.
5. Run `--selftest`.
6. Add the rule to the table above.

The self-test also fails when a `PAGE_RULES` pattern matches no page in `docs/`. A renamed folder therefore cannot turn a rule off without notice.
