"""Find (and optionally remove) self-redirects: a redirect_from entry whose
path resolves to the very page that declares it.

A page file docs/a/b/foo.md is served at /docs/a/b/foo(.html). A redirect_from
value that normalizes to that same served path is a self-redirect and must be
removed, because jekyll-redirect-from would build a stub at the page's own URL.

Scope: only files currently modified vs HEAD (the ones this work touched).
Run from repo root:  python3 scripts/clean_self_redirects.py [--apply]
"""
import re
import subprocess
import sys
from pathlib import Path


def norm(path):
    """Normalize a URL path for comparison: drop query, .html/.md, trailing /."""
    path = re.sub(r'\?.*$', '', path).strip()
    path = path.rstrip('/')
    path = re.sub(r'\.html?$', '', path)
    path = re.sub(r'\.md$', '', path)
    return path


def served_path(file_rel):
    # docs/a/b/foo.md  ->  /docs/a/b/foo
    return '/' + re.sub(r'\.md$', '', file_rel)


def changed_docs():
    out = subprocess.check_output(["git", "diff", "--name-only", "-z", "--", "docs/*.md"])
    return [f for f in out.decode().split("\0") if f]


def main():
    apply = '--apply' in sys.argv
    hits = []
    for f in changed_docs():
        p = Path(f)
        lines = p.read_text().split("\n")
        if not lines or lines[0].strip() != '---':
            continue
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == '---'), None)
        if end is None:
            continue
        own = norm(served_path(f))
        # locate redirect_from block
        key = next((i for i in range(1, end) if lines[i].rstrip() == 'redirect_from:'), None)
        if key is None:
            continue
        remove_idx = []
        j = key + 1
        while j < end and lines[j].lstrip().startswith('- '):
            val = lines[j].strip()[2:].strip()
            if norm(val) == own:
                remove_idx.append(j)
            j += 1
        if remove_idx:
            hits.append((f, [lines[i].strip()[2:].strip() for i in remove_idx]))
            if apply:
                for i in reversed(remove_idx):
                    del lines[i]
                # if redirect_from now has no entries, drop the empty key too
                if not (key + 1 < len(lines) and lines[key + 1].lstrip().startswith('- ')):
                    del lines[key]
                p.write_text("\n".join(lines))

    print(f"pages with self-redirect: {len(hits)}")
    for f, vals in hits:
        for v in vals:
            print(f"  {f}\n     - {v}")
    if hits and not apply:
        print("\nre-run with --apply to remove them")


if __name__ == '__main__':
    main()
