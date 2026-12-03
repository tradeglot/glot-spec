#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check that every relative Markdown link in the repository points at a file that exists.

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


def main() -> int:
    problems = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts or ".venv" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if PRIVATE_RE.search(line):
                problems.append(f"{md.relative_to(ROOT)}:{n}: reference to a private path")
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                path = target.split("#", 1)[0]
                resolved = (md.parent / path).resolve()
                if ROOT not in resolved.parents and resolved != ROOT:
                    problems.append(f"{md.relative_to(ROOT)}:{n}: link leaves the repository: {target}")
                elif not resolved.exists():
                    problems.append(f"{md.relative_to(ROOT)}:{n}: broken link: {target}")
    for p in problems:
        print(p)
    print(f"check_links: {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
