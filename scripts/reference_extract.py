# SPDX-License-Identifier: Apache-2.0
"""Read the standard library documents and pull out reference entries.

Used by build_reference.py. Three shapes are recognized in spec/stdlib/**/*.md:

  1. Signatures in plain ``` blocks: `fn name(params) -> result` (may span lines), followed by
     attribute lines such as `[stateful] [warmup: len] [reference: Pine v6 x · MQL5 y]`.
  2. Declarations in plain ``` blocks: `name: Type   // comment` (built-in values such as `position`).
  3. Tables whose header starts with Name, Field or Constant: one entry per backticked name in
     the first column. A bare field name is prefixed with the type named just before the table.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

FENCE_RE = re.compile(r"^```(\w*)\s*$")
HEADING_RE = re.compile(r"^(#{2,4})\s+(.*)$")
FN_NAME_RE = re.compile(r"^fn\s+([A-Za-z_][\w.]*)(<[^>(]*>)?\s*\(")
DECL_RE = re.compile(r"^([a-z_][\w.]*)\s*:\s*([^/=]+?)\s*(?://\s*(.*))?$")
ATTR_RE = re.compile(r"\[([a-zA-Z_ -]+?)(?::\s*((?:[^\[\]]|\[[^\[\]]*\])*))?\]")
INLINE_ATTR_RE = re.compile(r"\s\[(?:na|reference|stateful|warmup|only|async|mode|TGS-13)\b")
TICK_RE = re.compile(r"`([^`]+)`")
TYPE_HINT_RE = re.compile(r"`([A-Z][A-Za-z0-9]*)`")
TABLE_KINDS = {"name": "variable", "field": "field", "constant": "constant"}


@dataclass
class Section:
    file: str
    anchor: str
    title: str
    chapter: str
    prose: list[str] = field(default_factory=list)
    examples: list[str] = field(default_factory=list)


@dataclass
class Raw:
    name: str
    kind: str
    section: Section
    signature: str = ""
    attrs: dict = field(default_factory=dict)
    type: str = ""
    summary: str = ""
    columns: dict = field(default_factory=dict)


def slug(title: str) -> str:
    """GitHub heading anchor."""
    s = title.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def plain(md: str) -> str:
    """Markdown cell or sentence to plain text with backticks kept."""
    md = re.sub(r"\*\*(.+?)\*\*", r"\1", md)
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    return " ".join(md.split())


def parse_attrs(lines: list[str]) -> dict:
    attrs: dict = {}
    for line in lines:
        for key, val in ATTR_RE.findall(line):
            key = key.strip()
            attrs[key] = val.strip() if val else True
    return attrs


def split_fn(stmt: str) -> tuple[str, str]:
    """Return (signature, trailing comment) of a one-line or joined fn statement."""
    comment = ""
    depth, out, i = 0, [], 0
    while i < len(stmt):
        c = stmt[i]
        if c == '"':
            j = stmt.find('"', i + 1)
            j = len(stmt) - 1 if j < 0 else j
            out.append(stmt[i : j + 1]); i = j + 1; continue
        if stmt.startswith("//", i) and depth == 0:
            comment = stmt[i + 2 :].strip(); break
        if stmt.startswith("//", i):  # comment on a parameter line: drop it
            k = stmt.find("\n", i)
            i = len(stmt) if k < 0 else k; continue
        depth += c in "(["
        depth -= c in ")]"
        out.append(c); i += 1
    return " ".join("".join(out).split()).replace("( ", "(").replace(" )", ")").replace(", )", ")"), comment


TYPE_DEF_RE = re.compile(r"^(struct|enum|class|interface)\s+([A-Z]\w*)(<[^>]*>)?([^{]*)\{(.*)$")
FIELD_RE = re.compile(r"^\s*([a-z_]\w*)\s*:\s*([^,/]+?)\s*,?\s*(?://\s*(.*))?$")


def type_def(block: list[str], i: int, sec: Section) -> tuple[list[Raw], int]:
    """A struct/enum/class/interface definition starting at block[i]; returns entries and last line."""
    m = TYPE_DEF_RE.match(block[i].strip())
    kw, name = m.group(1), m.group(2)
    lines = [block[i]]
    depth = block[i].count("{") - block[i].count("}")
    while depth > 0 and i + 1 < len(block):
        i += 1
        lines.append(block[i])
        depth += block[i].split("//")[0].count("{") - block[i].split("//")[0].count("}")
    text = "\n".join(lines)
    comment = ""
    if "//" in lines[-1] and len(lines) == 1:
        text, comment = text.split("//", 1)[0].rstrip(), text.split("//", 1)[1].strip()
    out = [Raw(name, "type", sec, signature=text.rstrip(), summary=comment, type=kw)]
    if kw in ("struct", "class"):
        body = text[text.index("{") + 1 : text.rindex("}")] if "}" in text else ""
        parts = body.split("\n") if len(lines) > 1 else body.split(",")
        for part in parts:
            f = FIELD_RE.match(part)
            if f:
                out.append(Raw(f"{name}.{f.group(1)}", "field", sec, type=f.group(2).strip(), summary=f.group(3) or ""))
    return out, i


def code_entries(block: list[str], sec: Section) -> list[Raw]:
    out: list[Raw] = []
    i = 0
    while i < len(block):
        line = block[i].strip()
        if TYPE_DEF_RE.match(line):
            found, i = type_def(block, i, sec)
            out += found
            i += 1
            continue
        if block[i].startswith((" ", "\t")) and not FN_NAME_RE.match(line):
            i += 1
            continue
        m = FN_NAME_RE.match(line)
        if m:
            stmt = [block[i]]
            depth = line.count("(") - line.count(")")
            while depth > 0 and i + 1 < len(block):
                i += 1
                stmt.append(block[i])
                code = block[i].split("//")[0]
                depth += code.count("(") - code.count(")")
            attrs_lines = []
            while i + 1 < len(block) and block[i + 1].strip().startswith("["):
                i += 1
                attrs_lines.append(block[i])
            sig, comment = split_fn("\n".join(stmt))
            cut = INLINE_ATTR_RE.search(sig)
            if cut:
                attrs_lines.insert(0, sig[cut.start():])
                sig = sig[: cut.start()].rstrip()
            out.append(Raw(m.group(1), "function", sec, signature=sig, attrs=parse_attrs(attrs_lines), summary=comment))
        else:
            d = DECL_RE.match(line)
            if d and not line.startswith(("fn ", "struct", "enum", "type ")) and "(" not in d.group(1):
                out.append(Raw(d.group(1), "variable", sec, type=d.group(2).strip(), summary=d.group(3) or ""))
        i += 1
    return out


def table_entries(rows: list[list[str]], sec: Section, before: str) -> list[Raw]:
    head = [plain(c).lower() for c in rows[0]]
    kind = TABLE_KINDS.get(head[0])
    if not kind or (kind == "field" and "type" not in head):
        return []
    hints = TYPE_HINT_RE.findall(before) or TYPE_HINT_RE.findall(sec.title)
    owner = hints[-1] if hints else ""
    col = {h: n for n, h in enumerate(head)}
    out = []
    for row in rows[2:]:
        if len(row) < 2:
            continue
        names = [n.strip() for cell in TICK_RE.findall(row[0]) for n in cell.split()]
        type_ = plain(row[col["type"]]).strip("`") if "type" in col and col["type"] < len(row) else ""
        cols = {head[k]: plain(row[k]) for k in range(1, min(len(head), len(row)))}
        desc = cols.get("description") or cols.get("meaning") or cols.get("notes") or cols.get("used for") or ""
        if kind == "constant":
            value = next((v for k, v in cols.items() if k.startswith(("value", "string"))), "")
            desc = (desc[:1].upper() + desc[1:] + ". " if desc else "") + (f"Value {value}." if value else "")
        for n in names:
            n = n.strip(",")
            if not re.match(r"^\.?[A-Za-z_][\w.]*$", n):
                continue
            if n.startswith("."):
                n = (owner + n) if owner else n[1:]
            elif "." not in n and owner and kind == "field":
                n = f"{owner}.{n}"
            out.append(Raw(n, kind, sec, type=type_, summary=desc, columns=cols))
    return out


def parse_file(path: Path, root: Path) -> tuple[list[Raw], list[Section]]:
    rel = path.relative_to(root).as_posix()
    lines = path.read_text(encoding="utf-8").split("\n")
    chapter = ""
    sec = Section(rel, "", "", "")
    sections = [sec]
    raws: list[Raw] = []
    i = 0
    last_para = ""
    while i < len(lines):
        line = lines[i]
        h = HEADING_RE.match(line)
        if h:
            title = plain(h.group(2))
            if len(h.group(1)) == 2:
                chapter = title
            sec = Section(rel, slug(h.group(2)), title, chapter)
            sections.append(sec)
            i += 1
            continue
        f = FENCE_RE.match(line)
        if f:
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            body = lines[i + 1 : j]
            if f.group(1) == "glot":
                sec.examples.append("\n".join(body))
            elif f.group(1) == "":
                raws += code_entries(body, sec)
            i = j + 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in re.split(r"(?<!\\)\|", lines[i].strip())[1:-1]])
                i += 1
            if len(rows) > 2:
                raws += table_entries(rows, sec, last_para)
            continue
        if line.strip():
            sec.prose.append(line.strip())
            last_para = line
        i += 1
    return raws, sections
