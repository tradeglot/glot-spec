#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build the machine-readable Glot language reference: spec/reference/glot-reference.json.

Sources (nothing is typed twice):
  - spec/stdlib/{ta,core,data-and-trading,ml-and-testing}/*.md: signatures, attributes, tables,
    examples (see reference_extract.py);
  - spec/stdlib/compatibility/01-*.md and 03-*.md: Pine v6 and MQL5 names mapped to Glot;
  - spec/reference/language.toml: keywords, operators and basic types, written by hand.

Every example in the output parses with spec/grammar.ebnf (needs lark; without it, examples that
were not taken from the spec are left out so the output never carries an unchecked example).

Usage (from the repository root):
  python3 scripts/build_reference.py          # write the JSON
  python3 scripts/build_reference.py --check  # fail when the committed JSON is out of date
"""
from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference_extract as rx  # noqa: E402
import reference_examples as rex  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STDLIB = ROOT / "spec" / "stdlib"
OUT = ROOT / "spec" / "reference" / "glot-reference.json"
LANGUAGE = ROOT / "spec" / "reference" / "language.toml"
SUMMARIES = ROOT / "spec" / "reference" / "summaries.toml"
SPEC_URL = "https://github.com/tradeglot/glot-spec/blob/main/"
GROUPS = ("ta", "core", "data-and-trading", "ml-and-testing")
NONE_WORDS = {"", "none", "(none)", "no built-in", "none built in"}


def parse_reference(text: str) -> dict:
    """'Pine v6 math.abs · MQL5 MathAbs · TA-Lib X' -> {'pine': [...], 'mql5': [...], 'talib': [...]}."""
    out: dict = {}
    for part in re.split(r"\s+·\s+", text or ""):
        part = part.strip()
        for key, rx_ in (("pine", r"^Pine(?: v\d)?:?\s*"), ("mql5", r"^MQL5:?\s*"), ("talib", r"^TA-Lib:?\s*")):
            m = re.match(rx_, part)
            if m:
                val = part[m.end():].strip().strip("`")
                if val.lower() not in NONE_WORDS:
                    out.setdefault(key, []).append(val)
    return out


def column_refs(cols: dict) -> dict:
    """References from a table column such as '[reference]' or '[MQL5 reference]'."""
    out: dict = {}
    for head, val in cols.items():
        if "reference" not in head or not val:
            continue
        for chunk in re.split(r",\s*(?=(?:Pine|MQL5|TGS)\b)", val):
            chunk = chunk.strip()
            if chunk.startswith("Pine"):
                v = re.sub(r"^Pine:?\s*", "", chunk).strip()
                if v.lower() not in NONE_WORDS and "by hand" not in v:
                    out.setdefault("pine", []).append(v.replace("`", ""))
            elif chunk.startswith("TGS"):
                continue
            elif "mql5" in head or chunk.startswith("MQL5") or re.match(r"^`?[A-Z_]{3,}", chunk):
                out.setdefault("mql5", []).append(re.sub(r"^MQL5:?\s*", "", chunk).replace("`", ""))
    return out


# Reference pages in reading order (the order of tradeglot.com/docs/reference): (source stem, slug, title, part).
PAGES = [
    ("", "keywords", "Keywords", "Language"),
    ("", "operators", "Operators", "Language"),
    ("01-operators-and-type-rules", "types", "Basic types", "Language"),
    ("01-built-in-series-and-bar", "built-ins", "Built-in series and bar state", "Built-ins"),
    ("01-moving-averages", "ta-moving-averages", "ta: moving averages", "Technical analysis"),
    ("02-trend", "ta-trend", "ta: trend", "Technical analysis"),
    ("03-momentum-and-oscillators", "ta-momentum", "ta: momentum and oscillators", "Technical analysis"),
    ("04-volatility-and-bands", "ta-volatility", "ta: volatility and bands", "Technical analysis"),
    ("05-volume", "ta-volume", "ta: volume", "Technical analysis"),
    ("06-price-structure", "ta-price-structure", "ta: price structure", "Technical analysis"),
    ("07-statistics", "ta-statistics", "ta: statistics", "Technical analysis"),
    ("08-series-utilities", "ta-series", "ta: series utilities", "Technical analysis"),
    ("02-units-units-price-money-qty", "units", "Units: price, money, qty", "Core"),
    ("03-math", "math", "math", "Core"),
    ("04-str", "str", "str", "Core"),
    ("05-time", "time", "time and timeframe", "Core"),
    ("06-color", "color", "color", "Core"),
    ("07-array-t", "array", "array", "Core"),
    ("08-map-k-v", "map", "map", "Core"),
    ("09-matrix-float", "matrix", "matrix", "Core"),
    ("10-struct-class-enum-interface-generics", "user-types", "struct, class, enum, interface", "Core"),
    ("02-data-data-symbols-symbol-info", "data", "data and symbol info", "Data and trading"),
    ("03-session-trading-sessions-and-market", "session", "session", "Data and trading"),
    ("04-trade-place-modify-close-cancel", "trade", "trade", "Data and trading"),
    ("05-position-positions-orders-trades", "positions", "position, orders, trades", "Data and trading"),
    ("06-account-account-read-only", "account", "account", "Data and trading"),
    ("07-dist-distances-and-pip-rules", "dist", "dist: distances", "Data and trading"),
    ("08-risk-block-the-risk-gate", "risk", "risk block", "Data and trading"),
    ("09-expert-events", "events", "expert events", "Data and trading"),
    ("10-alert", "alert", "alert", "Data and trading"),
    ("11-draw-drawing-on-the-chart", "draw", "Drawing: plot, line, label, box, table", "Data and trading"),
    ("01-ml-loading-and-running-models", "ml", "ml: models", "Machine learning and testing"),
    ("02-ml-features-built-in-normalized", "ml-features", "ml.features", "Machine learning and testing"),
    ("03-ml-scaler-frozen-parameter-normalization", "ml-scaler", "ml.scaler", "Machine learning and testing"),
    ("04-test-fixture-expect-testing-in", "testing", "test, fixture, expect", "Machine learning and testing"),
    ("05-replay-replay-and-trade-explanation", "replay", "replay", "Machine learning and testing"),
    ("06-log-and-backtest", "log-backtest", "log and backtest", "Machine learning and testing"),
]
LANGUAGE_SOURCES = {"keywords": "spec/glot-spec-0.3.md#keywords-37",
                    "operators": "spec/glot-spec-0.3.md#6-expressions-and-control-flow"}
PAGE_BY_STEM = {stem: slug for stem, slug, _, _ in PAGES if stem}


def page_of(sec: rx.Section) -> str:
    return PAGE_BY_STEM.get(Path(sec.file).stem, "")


def summary_for(raw: rx.Raw) -> str:
    """The trailing comment of a signature or the description cell of a table; nothing guessed."""
    return raw.summary


def namespace(name: str) -> str:
    return name.split(".")[0] if "." in name else ""


def collect() -> dict:
    entries: dict[str, dict] = {}
    for group in GROUPS:
        for path in sorted((STDLIB / group).glob("*.md")):
            if path.stem not in PAGE_BY_STEM:
                continue
            raws, sections = rx.parse_file(path, ROOT)
            file_pool = [ex for sec in sections for ex in sec.examples]
            for raw in raws:
                add(entries, raw)
                entries[raw.name].setdefault("_file_pool", file_pool)
                GLOBAL_POOL.extend(x for x in file_pool if x not in GLOBAL_POOL)
    return entries


GLOBAL_POOL: list[str] = []


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def add(entries: dict, raw: rx.Raw) -> None:
    kind = raw.kind
    if kind == "function" and raw.name[:1].isupper():
        kind = "method"
    e = entries.get(raw.name)
    refs = parse_reference(raw.attrs.get("reference", "")) if raw.attrs else column_refs(raw.columns)
    if e is None:
        e = entries[raw.name] = {
            "name": raw.name, "kind": kind, "namespace": namespace(raw.name), "page": page_of(raw.section),
            "section": raw.section.title, "source": f"{raw.section.file}#{raw.section.anchor}",
            "summary": summary_for(raw), "signatures": [], "type": raw.type,
            "attributes": {}, "pine": [], "mql5": [], "talib": [], "examples": [],
        }
    if raw.signature and raw.signature not in e["signatures"]:
        e["signatures"].append(raw.signature)
    for k, v in (raw.attrs or {}).items():
        if k != "reference":
            e["attributes"].setdefault(k, v)
    for k, vals in refs.items():
        for v in vals:
            if v not in e[k]:
                e[k].append(v)
    if not e["summary"]:
        e["summary"] = summary_for(raw)
    pool = e.setdefault("_pool", [])
    for ex in raw.section.examples:
        if ex not in pool:
            pool.append(ex)


COMPAT = {"pine": "compatibility/01-pine-v6-v5-to-glot.md", "mql5": "compatibility/03-mql5-to-glot.md"}
LEAD_RE = re.compile(r"^([A-Za-z_][\w.]*)")


def compat_tables(entries: dict) -> dict:
    """Mapping rows from the conversion tables; also fills empty pine/mql5 lists of entries."""
    maps: dict = {}
    for lang, file in COMPAT.items():
        rows = []
        text = (STDLIB / file).read_text(encoding="utf-8").split("\n")
        section = ""
        for line in text:
            if line.startswith("### "):
                section = rx.plain(line[4:])
            if not line.startswith("|") or line.startswith("| ---"):
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if len(cells) < 2 or cells[0] in ("Pine", "MQL5"):
                continue
            src = [rx.plain(t) for t in rx.TICK_RE.findall(cells[0])]
            glot = [t for t in rx.TICK_RE.findall(cells[1])]
            rows.append({"section": section, "source": rx.plain(cells[0]).replace("\\|", "|"),
                         "glot": rx.plain(cells[1]).replace("\\|", "|"),
                         "note": rx.plain(cells[2]).replace("\\|", "|") if len(cells) > 2 else "",
                         "use": rx.plain(cells[3]).strip("`") if len(cells) > 3 else ""})
            first = LEAD_RE.match(glot[0]) if glot else None
            targets = {first.group(1)} if first and first.group(1) in entries and \
                entries[first.group(1)]["kind"] in ("function", "method") else set()
            names = [m.group(1) for s in src if (m := LEAD_RE.match(s))]
            for t in targets:
                if not entries[t][lang]:
                    entries[t][lang] = names[:3]
                rows[-1].setdefault("links", []).append(t)
        maps[lang] = rows
    return maps


def language_entries() -> list[dict]:
    data = tomllib.loads(LANGUAGE.read_text(encoding="utf-8"))
    out = []
    for kind, page in (("keyword", "keywords"), ("operator", "operators"), ("type", "types")):
        for item in data.get(kind, []):
            out.append({"name": item["name"], "kind": kind, "namespace": "", "page": page,
                        "section": item.get("section", ""), "source": item.get("source", ""),
                        "summary": item["summary"], "signatures": item.get("signatures", []),
                        "type": item.get("type", ""), "attributes": {},
                        "pine": item.get("pine", []), "mql5": item.get("mql5", []), "talib": [],
                        "examples": [item["example"]] if item.get("example") else []})
    return out


def build() -> dict:
    entries = collect()
    maps = compat_tables(entries)
    lang = language_entries()
    extra = tomllib.loads(SUMMARIES.read_text(encoding="utf-8"))
    summaries = extra["summaries"]
    hand = {k: [v] for k, v in extra.get("examples", {}).items()}
    unknown = sorted((set(summaries) | set(hand)) - set(entries))
    if unknown:
        raise SystemExit(f"build_reference: summaries.toml names unknown entries: {unknown}")
    for name, text in summaries.items():
        entries[name]["summary"] = text
    for e in entries.values():
        if not e["summary"] and e["kind"] == "field" and "." in e["name"]:
            owner, member = e["name"].rsplit(".", 1)
            e["summary"] = f"Field {member} of {owner}."
    checker = rex.Checker()
    for e in entries.values():
        pools = [e.pop("_pool", []), e.pop("_file_pool", []), GLOBAL_POOL]
        e["examples"] = rex.pick(e, pools, checker) or [x for x in hand.get(e["name"], []) if checker.ok(x)]
    for e in lang:
        e["examples"] = [x for x in e["examples"] if checker.ok(x)]
        e["id"] = e["kind"] + ":" + e["name"]
        entries[e["id"]] = e
    for key, e in entries.items():
        e.setdefault("id", key)
        for k in ("pine", "mql5", "talib", "examples"):
            e[k] = e[k][:4]
    order = {slug: n for n, (_, slug, _, _) in enumerate(PAGES)}
    ordered = sorted(entries.values(), key=lambda e: (order.get(e["page"], 99), e["name"].lower()))
    return {
        "format": "glot-reference/1",
        "glot": "0.3",
        "status": "draft: every name may change before Glot 1.0",
        "license": "CC BY 4.0, (c) TradeGlot; see LICENSE",
        "source": SPEC_URL,
        "pages": [{"id": slug, "title": title, "part": part,
                   "source": next((rel(p) for p in STDLIB.rglob(stem + ".md")), "") if stem else LANGUAGE_SOURCES[slug]}
                  for stem, slug, title, part in PAGES],
        "entries": [{k: v for k, v in e.items() if v not in ("", [], {})} for e in ordered],
        "conversions": maps,
    }


def main(argv: list[str]) -> int:
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("build_reference: spec/reference/glot-reference.json is out of date; run scripts/build_reference.py")
            return 1
        print(f"build_reference: up to date ({len(data['entries'])} entries)")
        return 0
    OUT.write_text(text, encoding="utf-8")
    kinds: dict = {}
    for e in data["entries"]:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    with_ex = sum(1 for e in data["entries"] if e.get("examples"))
    print(f"build_reference: {len(data['entries'])} entries {kinds}, {with_ex} with examples")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
