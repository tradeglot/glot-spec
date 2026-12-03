# Glot language reference data

[`glot-reference.json`](glot-reference.json) lists every keyword, operator, type, built-in value and standard library entry of Glot draft 0.3 in one machine-readable file. The language reference at [tradeglot.com/docs/reference](https://tradeglot.com/docs/reference/), editor hints and AI tools are built from it.

The file is **generated**; never edit it by hand. It is rebuilt from:

| Source | What it gives |
| --- | --- |
| [`../stdlib/`](../stdlib/README.md) (`ta`, core, data and trading, machine learning and testing) | Signatures, attributes (`stateful`, `warmup`, `na`), fields, constants, examples, and Pine Script v6 / MQL5 / TA-Lib equivalents from each `[reference: ...]` tag |
| [`../stdlib/compatibility/`](../stdlib/compatibility.md) | The Pine Script v6 and MQL5 conversion tables (`conversions`), and equivalents for entries that have no `[reference: ...]` tag |
| [`language.toml`](language.toml) | Keywords, operators and basic types, written by hand from the specification (§2, §4, §5, §6) |
| [`summaries.toml`](summaries.toml) | One-sentence summaries and short examples for entries whose spec section has none |

The specification stays normative: when the JSON and a spec document disagree, the spec document wins and the JSON is rebuilt.

## Rebuild and check

```sh
python3 -m venv .venv && .venv/bin/pip install lark==1.3.1
.venv/bin/python scripts/build_reference.py           # rewrite glot-reference.json
.venv/bin/python scripts/build_reference.py --check   # CI: fail when it is out of date
```

Every example in the file parses with [`../grammar.ebnf`](../grammar.ebnf); an example that does not parse is left out. A key in `summaries.toml` that names no entry fails the build, so the hand-written parts cannot drift from the spec.

## Format `glot-reference/1`

```jsonc
{
  "format": "glot-reference/1",
  "glot": "0.3",
  "status": "draft: every name may change before Glot 1.0",
  "pages": [{ "id": "ta-moving-averages", "title": "ta: moving averages", "part": "Technical analysis", "source": "spec/stdlib/ta/01-moving-averages.md" }],
  "entries": [{
    "id": "ta.ema",                      // unique; keywords, operators and basic types are "keyword:if", "operator:??", "type:int"
    "name": "ta.ema",
    "kind": "function",                  // keyword | operator | type | function | method | variable | field | constant
    "namespace": "ta",
    "page": "ta-moving-averages",        // one of pages[].id
    "section": "ta.ema",
    "source": "spec/stdlib/ta/01-moving-averages.md#taema",
    "summary": "Exponential moving average.",
    "signatures": ["fn ta.ema(src: series<float<U>>, len: simple int, style: simple Style = pine) -> series<float<U>>"],
    "type": "",                          // for variables, fields and constants
    "attributes": { "stateful": true, "warmup": "len-1 (pine) · 0 (mt5)", "na": "R" },
    "examples": ["let ema_value = ta.ema(close, 14)"],
    "pine": ["ta.ema"], "mql5": ["iMA(MODE_EMA)"], "talib": ["EMA"]
  }],
  "conversions": {
    "pine": [{ "section": "1.8 `ta.*`", "source": "...", "glot": "...", "note": "...", "use": "native", "links": ["ta.ema"] }],
    "mql5": []
  }
}
```

Empty fields are left out. Within `1.x` the format only gains fields.

## License

Like the rest of the specification, the data is licensed under [CC BY 4.0](../../LICENSE). Pine Script is a trademark of TradingView, Inc.; MetaTrader and MQL5 are trademarks of MetaQuotes Ltd. They are named only to describe equivalents.
