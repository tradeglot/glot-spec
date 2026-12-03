# SPDX-License-Identifier: Apache-2.0
"""Examples for reference entries: taken from the spec when one uses the name, otherwise a short
call built from the signature. Every example is parsed with spec/grammar.ebnf before it is kept.
"""
from __future__ import annotations

import re

import check_grammar as cg

MAX_LINES = 10
# Argument values by parameter name, then by type. A parameter that matches neither leaves the
# function without a generated example (better none than a misleading one).
BY_NAME = {
    "src": "close", "source": "close", "src1": "close", "src2": "open", "high": "high", "low": "low",
    "open": "open", "close": "close", "volume": "volume", "vol": "volume", "len": "14", "length": "14",
    "fast": "12", "slow": "26", "signal": "9", "mult": "2.0", "cond": "close > open", "title": '"My value"',
    "t": "time", "price": "close", "a": "close", "b": "open", "x": "close", "y": "open",
}
BY_TYPE = [
    (re.compile(r"^(series<)?float(<\w+>)?>?\??$"), "close"),
    (re.compile(r"^(simple |series<)?int>?$"), "14"),
    (re.compile(r"^(series<)?bool>?$"), "close > open"),
    (re.compile(r"^string$"), '"text"'),
    (re.compile(r"^(series<)?time>?$"), "time"),
    (re.compile(r"^duration$"), "5m"),
    (re.compile(r"^timeframe$"), "H1"),
    (re.compile(r"^color$"), "color.up"),
]


class Checker:
    """Parses examples with the grammar; without lark every example is rejected except spec ones."""

    def __init__(self) -> None:
        try:
            from lark import Lark
            from lark.exceptions import LarkError
        except ImportError:
            self.frag = None
            return
        grammar = cg.ebnf_to_lark(cg.GRAMMAR.read_text(encoding="utf-8"))
        self.frag = Lark(grammar, start="fragment", parser="earley", lexer="dynamic", ambiguity="resolve")
        self.file = Lark(grammar, start="file", parser="earley", lexer="dynamic", ambiguity="resolve")
        self.error = LarkError
        self.cache: dict[str, bool] = {}

    def ok(self, code: str) -> bool:
        if self.frag is None:
            return False
        if code not in self.cache:
            src = cg.preprocess(code)
            parser = self.file if src.lstrip().startswith("glot ") else self.frag
            try:
                parser.parse(src)
                self.cache[code] = True
            except self.error:
                self.cache[code] = False
        return self.cache[code]


def mentions(code: str, name: str) -> bool:
    return re.search(r"(?<![\w.])" + re.escape(name) + r"(?![\w])", code) is not None


def from_spec(entry: dict, pool: list[str]) -> list[str]:
    """Spec examples of the entry's section that use its name, shortest first."""
    name = entry["name"]
    hits = [c.strip("\n") for c in pool if mentions(c, name) and c.count("\n") < MAX_LINES]
    if not hits and "." in name and entry["kind"] in ("function", "method"):
        short = "." + name.split(".")[-1] + "("
        hits = [c.strip("\n") for c in pool if short in c and c.count("\n") < MAX_LINES]
    return sorted(hits, key=len)[:2]


def split_params(sig: str) -> list[str]:
    start = sig.find("(")
    if start < 0:
        return []
    depth, cur, out = 0, [], []
    for c in sig[start + 1:]:
        if c in "(<[{":
            depth += 1
        elif c in ")>]}":
            if depth == 0:
                break
            depth -= 1
        if c == "," and depth == 0:
            out.append("".join(cur).strip()); cur = []
        else:
            cur.append(c)
    if "".join(cur).strip():
        out.append("".join(cur).strip())
    return out


def arg_for(param: str) -> str | None:
    if "=" in param or param.startswith("..."):
        return ""  # optional: left out
    name, _, type_ = param.partition(":")
    name, type_ = name.strip(), type_.strip()
    if name in BY_NAME:
        return BY_NAME[name]
    for rx_, val in BY_TYPE:
        if rx_.match(type_):
            return val
    return None


def generated(entry: dict) -> str | None:
    if entry["kind"] != "function" or not entry.get("signatures"):
        return None
    sig = entry["signatures"][0]
    args = []
    for p in split_params(sig):
        a = arg_for(p)
        if a is None:
            return None
        if a:
            args.append(a)
    call = f"{entry['name']}({', '.join(args)})"
    ret = sig.rsplit("->", 1)[-1].strip() if "->" in sig else "void"
    if ret.startswith("void"):
        return call
    var = re.sub(r"\W", "_", entry["name"].split(".")[-1]) + "_value"
    return f"let {var} = {call}"


def pick(entry: dict, pools: list[list[str]], checker: Checker) -> list[str]:
    """Spec example from the entry's own section, else a generated one-line call, else a spec
    example from the same file or the whole library."""
    def first(pool: list[str]) -> list[str]:
        return [c for c in from_spec(entry, pool) if checker.frag is None or checker.ok(c)][:1]
    found = first(pools[0])
    if found:
        return found
    gen = generated(entry)
    if gen and checker.ok(gen):
        return [gen]
    for pool in pools[1:]:  # from elsewhere only short snippets, not whole programs or tests
        found = first([c for c in pool if c.count("\n") < 6 and not c.lstrip().startswith(("glot ", "test "))])
        if found:
            return found
    return []
