# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.2

Status: draft for review · 2026-12-02 · Accompanies `../glot-spec-0.3.md` (§3, 5, 9, 11, 14, 19), `../conversion-examples.md`, and the conventions in [README.md](README.md).
This file says what the converter (Pine/MQL to Glot) does with each function, variable, and construct. The reverse direction (Glot to Pine v6, MQL5, MQL4) is in [export.md](export.md). Pine/MQL function names keep their original spelling. Glot names here come from the source files, in priority order: the spec, `data-and-trading.md`, `core.md`, `ta.md`, `ml-and-testing.md`. Where a name is not there yet, the closest name was chosen or the name was added to the source file (list in [decisions.md](decisions.md), group 1). Items where Pine/MQL behavior is uncertain are tagged "(to verify)" or, where a decision covers them, "(verify in conformance, decision 2.x)".

## 0. How to read

### The "Use" column

| Value | Meaning |
| --- | --- |
| `native` | Converts directly to the native Glot API, no `use compat.*` needed |
| `compat` | Only runs with the original meaning through the `compat.pine` / `compat.mql5` / `compat.mql4` layer; the "modernize" tool suggests moving gradually to the native API (spec §11). Code that uses `compat` loses 10 portability points (§19) |
| `native/compat` | Converts to the native API when the source uses a common pattern; uses `compat` when the source uses a rare pattern the native API does not yet cover |
| `none` | Cannot be converted; the converter stops at that line and reports error `GLT-Cxxxx` (§6) |

### Major semantic differences (apply to every table)

| Difference | Pine/MQL | Glot | What the converter does |
| --- | --- | --- | --- |
| Look-ahead | `lookahead_on` without a `[1]` shift; `iClose` on a higher timeframe | `lookahead = off` by default; `GLT-E0101` in `strategy`/`expert` | Changes to `off` and records in the report that results will differ |
| Stateful function in a branch | Pine only warns | Error `GLT-E0201` | Hoists it out of the branch; if it cannot be hoisted, wraps it in `@conditional_state` |
| Size | Fixed (lots, contracts) | `risk_pct` / `equity_pct` / `lots` | Lets the user choose "close to original" or "portable"; `lots` raises `GLT-W0301` |
| Units | Unlabeled floats | Labels `px`, `dist`, `pct`, `money`, `qty` | Infers labels; errors `GLT-E0801`/`E0802` if the original adds values incorrectly |
| Order price | `NormalizeDouble`, `mintick` | `price` fixed decimal | Drops `NormalizeDouble` |
| Time | Broker server time (MQL), exchange time zone (Pine) | Explicit time zone | Asks the user to choose `tz` (§4 and §5) |
| Integer division | Pine: `/` always yields a float | `int / int` always yields `float` (`int` division by 0 is `GLT-E0214`; decision 0.9) | Needs no cast for Pine's `/`; MQL integer division needs an explicit `int(...)` truncation |
| Reversing a position | A `strategy.entry` in the opposite direction closes then opens the opposite position | `trade.sell` while long reduces the position (netting) | `compat.pine` emits `trade.close_all()` then the new order; native API: the author chooses |
| Color opacity | Pine `transp` 0 = opaque, 100 = transparent | `#RRGGBBAA` (AA = opacity) | Converts with `AA = round(255 * (100 - transp) / 100)` |
| Array index | MQL plain arrays: 0 = oldest; `AsSeries`: 0 = newest | Series: `[0]` is newest | Tracks each array's `AsSeries` flag (§5) |
| `for` range | Pine `for i = a to b` includes `b`, counts down automatically when `a > b` | `a..b` half-open; `a..=b` includes `b`; `b < a` is an empty range | Converts to `for i in a..=b`; if the direction is unknown, uses `while` |
| Day of week | Pine: Sunday = 1; MQL5 `day_of_week`: Sunday = 0 | ISO: Monday = 1, Sunday = 7 (`core.md` §5.3, `data-and-trading.md` §3.1; decision 1.27) | Converts constants by name, converts numbers in session strings |
| `na` mid-series in recursive functions (EMA, RMA...) | Pine re-seeds with an SMA after `na` | Keeps the previous value (rule R, `ta.md` §0.4; accepted) | `compat.pine` reproduces Pine's behavior; code converted to native Glot uses rule R, and the report records the difference |

### Converter workflow

1. Upgrade old Pine to v5 (§2), then convert v5/v6.
2. Parse, build the tree, infer types and unit labels.
3. Convert each function per the tables; recognize familiar patterns (§5).
4. Generate the conversion report: which lines converted automatically, which changed semantics, which could not be converted, and the portability score.
5. Generate an accompanying `test` block; compare against the original output (TradingView, Strategy Tester) when data is available.
6. Where the converter cannot translate a part, AI may rewrite it (§6 rule 3; decision 1.15).

---

## Section files

Each section lives in its own file so agents can read one part at a time.

- [1. Pine v6 / v5 to Glot](compatibility/01-pine-v6-v5-to-glot.md)
- [2. Pine v4 to v5: the part the converter upgrades itself](compatibility/02-pine-v4-to-v5-the.md)
- [3. MQL5 to Glot](compatibility/03-mql5-to-glot.md)
- [4. MQL4 to Glot](compatibility/04-mql4-to-glot.md)
- [5. Recognized code patterns](compatibility/05-recognized-code-patterns.md)
- [6. Non-convertible list and error messages](compatibility/06-non-convertible-list-and-error.md)
- [7. Open items](compatibility/07-open-items.md)
