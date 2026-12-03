#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check that every ```glot example in spec/ parses with spec/grammar.ebnf.

The parser is generated from grammar.ebnf at run time (rule: "a parser generated from
grammar.ebnf accepts every example in the spec"). It is a reference check for the
documents, not a production parser.

How it works:
  1. Translate the EBNF dialect of grammar.ebnf into a Lark grammar (Earley, dynamic lexer).
  2. Pre-process each example: strip comments, drop newlines the grammar ignores
     (inside ( ) [ ], after a binary operator, comma, "=" or "=>", before "."),
     and replace the documentation placeholder "..." by an identifier.
  3. Parse a block that starts with "glot <version>" as a whole file; any other block as a
     fragment (a sequence of top-level items).

Needs the `lark` package (pip install lark); without it the script says so and exits 0.

Usage (from the repository root):
  python3 scripts/check_grammar.py            # all examples, summary + failures
  python3 scripts/check_grammar.py -v         # also print the error for each failure
  python3 scripts/check_grammar.py FILE.md    # only examples in FILE.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"
GRAMMAR = SPEC / "grammar.ebnf"

KEYWORDS = (
    "glot indicator strategy expert library input let mut var varip const fn return struct enum "
    "class interface impl if else for in while match break continue and or not na true false "
    "import export use each test"
).split()

BLOCK_RE = re.compile(r"^```glot[^\n]*\n(.*?)^```", re.S | re.M)
RULE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*;\s*$", re.S | re.M)


def ebnf_to_lark(text: str) -> str:
    text = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    out = []
    for name, body in RULE_RE.findall(text):
        body = " ".join(body.split())
        if name in ("NL", "EOF"):
            continue
        if name == "IDENT":
            kw = "|".join(sorted(KEYWORDS, key=len, reverse=True))
            out.append(f"IDENT: /(?!(?:{kw})(?![A-Za-z0-9_]))[A-Za-z_][A-Za-z0-9_]*/")
            continue
        if name == "COMMENT":
            continue
        if name.isupper():
            out.append(f"{name}: {body}")
        else:
            out.append(f"{name}: {body}")
    grammar = "\n".join(out)
    grammar = re.sub(r"\bEOF\b", "", grammar)
    grammar += r"""
NL: /\n/
fragment: NL* (program_decl (NL+ top_item)* | top_item (NL+ top_item)*)? NL*
%import common.WS_INLINE
%ignore WS_INLINE
"""
    return grammar


BINARY_TAIL = re.compile(
    r"(,|=>|(?<![=!<>+\-*/%])=|\+=|-=|\*=|/=|%=|\+|(?<!-)-|\*|/|\s%|\?\?|\s\?|==|!=|<=|>=|\s<|\s>|\.\.=|\.\.|\band|\bor|\bimplies|->)\s*$"
)


def strip_comments(src: str) -> str:
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append(src[i : j + 1])
            i = j + 1
        elif src.startswith("//", i):
            while i < n and src[i] != "\n":
                i += 1
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            seg = src[i : (j + 2 if j >= 0 else n)]
            out.append("\n" * seg.count("\n"))
            i = j + 2 if j >= 0 else n
        else:
            out.append(c)
            i += 1
    return "".join(out)


def preprocess(src: str) -> str:
    src = strip_comments(src)
    src = src.replace("...", "elided_")
    src = src.replace("…", "elided_")
    lines = src.split("\n")
    result: list[str] = []
    depth = 0
    for line in lines:
        stripped = line.rstrip()
        # bracket depth counts ( and [ only, outside strings
        if result and (depth > 0 or BINARY_TAIL.search(result[-1]) or stripped.lstrip().startswith(".")) and stripped.strip():
            if not stripped.lstrip().startswith(".."):
                result[-1] = result[-1] + " " + stripped.strip()
            else:
                result[-1] = result[-1] + " " + stripped.strip()
        else:
            result.append(stripped)
        in_str = False
        k = 0
        while k < len(stripped):
            ch = stripped[k]
            if ch == '"':
                in_str = not in_str
            elif ch == "\\" and in_str:
                k += 1
            elif not in_str:
                if ch in "([":
                    depth += 1
                elif ch in ")]":
                    depth = max(0, depth - 1)
            k += 1
    return "\n".join(result).strip("\n") + "\n"


def examples(paths: list[Path]):
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for m in BLOCK_RE.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            yield path, line, m.group(1)


def main(argv: list[str]) -> int:
    verbose = "-v" in argv
    files = [Path(a) for a in argv if not a.startswith("-")]
    try:
        from lark import Lark
        from lark.exceptions import LarkError
    except ImportError:
        print("check_grammar: lark not installed (pip install lark); skipped")
        return 0

    grammar = ebnf_to_lark(GRAMMAR.read_text(encoding="utf-8"))
    file_parser = Lark(grammar, start="file", parser="earley", lexer="dynamic", ambiguity="resolve")
    frag_parser = Lark(grammar, start="fragment", parser="earley", lexer="dynamic", ambiguity="resolve")

    paths = files or sorted(p for p in SPEC.rglob("*.md"))
    total, failed = 0, []
    for path, line, code in examples(paths):
        total += 1
        src = preprocess(code)
        parser = file_parser if src.lstrip().startswith("glot ") else frag_parser
        try:
            parser.parse(src)
        except LarkError as exc:
            failed.append((path, line, exc))
    for path, line, exc in failed:
        msg = str(exc).strip().splitlines()[0] if not verbose else str(exc).strip()
        print(f"{path.relative_to(ROOT)}:{line}: {msg}")
    print(f"check_grammar: {total - len(failed)}/{total} examples parse")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
