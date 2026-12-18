#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check that every relative Markdown link in the repository points at a file that exists.

A `#anchor` part (in a link to a Markdown file or a same-file link) must match a heading
of the target file, using GitHub's slug rules, or an explicit `<a id="...">` / `<a name="...">`.

Also fails on links that leave the repository, and on references to private TradeGlot
paths (internal documents that are not part of this public specification).

Usage (from the repository root): python3 scripts/check_links.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
# Paths that only exist in private repositories; they must never appear here.
PRIVATE_RE = re.compile(r"docs/(adr|plan|integrations|architecture|glot-spec)/|glot-core/|AGENTS\.md|scripts/find\.py")

HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^ {0,3}(```|~~~)")
ANCHOR_TAG_RE = re.compile(r"""<a\s+(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
_anchor_cache: dict[Path, set[str]] = {}


def slug(heading: str) -> str:
    """GitHub heading slug: rendered text, lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # links and images keep their text
    parts = text.split("`")  # inline HTML outside code spans is not part of the text
    text = "".join(p if i % 2 else re.sub(r"<[^>]+>", "", p) for i, p in enumerate(parts))
    text = text.replace("*", "")
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(md: Path) -> set[str]:
    """Every anchor a link may name in `md`: heading slugs (duplicates get -1, -2) and <a id>."""
    if md in _anchor_cache:
        return _anchor_cache[md]
    found: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in md.read_text(encoding="utf-8").splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found.update(ANCHOR_TAG_RE.findall(line))
        m = HEADING_RE.match(line)
        if m:
            base = slug(m.group(2))
            n = counts.get(base, 0)
            counts[base] = n + 1
            found.add(base if n == 0 else f"{base}-{n}")
    _anchor_cache[md] = found
    return found


def check_link(md: Path, n: int, target: str) -> str | None:
    """Return a problem for one link target, or None when it resolves."""
    where = f"{md.relative_to(ROOT)}:{n}"
    path, _, anchor = target.partition("#")
    resolved = (md.parent / path).resolve() if path else md
    if ROOT not in resolved.parents and resolved != ROOT:
        return f"{where}: link leaves the repository: {target}"
    if not resolved.exists():
        return f"{where}: broken link: {target}"
    if anchor and resolved.suffix == ".md" and anchor.lower() not in anchors(resolved):
        return f"{where}: broken anchor: {target}"
    return None


def main() -> int:
    problems = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts or ".venv" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        in_fence = False
        for n, line in enumerate(text.splitlines(), 1):
            if PRIVATE_RE.search(line):
                problems.append(f"{md.relative_to(ROOT)}:{n}: reference to a private path")
            if FENCE_RE.match(line):
                in_fence = not in_fence
            if in_fence:
                continue
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z]+:", target):
                    continue
                problem = check_link(md, n, target)
                if problem:
                    problems.append(problem)
    for p in problems:
        print(p)
    print(f"check_links: {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
