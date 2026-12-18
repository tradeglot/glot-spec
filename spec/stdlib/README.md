# Glot 0.3 Standard Library: Conventions and Table of Contents

Status: complete draft, being settled for the Glot 1.0 release candidate · Accompanies `../glot-spec-0.3.md` and `../grammar.ebnf`. Behavior questions found by the reference implementation are decided in [decisions.md](decisions.md).

## Table of contents

| File | Module |
| --- | --- |
| [ta.md](ta.md) | `ta`: averages, trend, momentum, volatility, volume, price structure, statistics, series utilities |
| [core.md](core.md) | Core types and utilities: `math`, `units`, `str`, `time`, `color`, `array`, `map`, `matrix`, time-series operators |
| [data-and-trading.md](data-and-trading.md) | `data`, `symbol`, `session`, `trade`, `position`, `orders`, `account`, `dist`, `risk`, `alert`, `draw` |
| [ml-and-testing.md](ml-and-testing.md) | `ml`, `test`, `fixture`, `expect`, `replay`, `log`, `backtest` |
| [compatibility.md](compatibility.md) | `compat.pine`, `compat.mql5`, `compat.mql4`: full mapping tables to Glot |
| [export.md](export.md) | Exporter (reverse direction): Glot to Pine v6, MQL5, MQL4 mapping tables, export levels, `GLT-X` codes |
| [error-codes.md](error-codes.md) | The single error-code registry: every `GLT-E`, `W`, `R`, `C`, `X` code, one meaning per code |
| [decisions.md](decisions.md) | Decision log: the single record of decided items, numeric behavior to verify, provisional numbers (three groups) |

## 1. Signature notation

```
fn ta.ema(src: series<float<U>>, len: int) -> series<float<U>>
   [stateful] [warmup: len] [na: skip leading na values, na mid-series keeps the previous value]
```

| Symbol | Meaning |
| --- | --- |
| `series<T>` | A per-bar series. Passing a single value where a `series` is expected lifts it to a constant series |
| `float<U>` | A float carrying unit label `U` (a type variable). The function preserves the label: `px` in, `px` out |
| `float<px>`, `float<dist>`, `float<pct>`, `float` | Concrete labels; an unlabeled `float` is a unitless number |
| `T?` | May be `na` |
| `simple int` | A value known before the first bar runs (constant, `input`); does not change per bar. Indicator lengths must be `simple` |
| `[stateful]` | Stateful function: each call site has its own state; calling it in a branch or loop is error `GLT-E0201` |
| `[warmup: N]` | Number of leading bars that return `na` (counted on data without `na`) |
| `[na: ...]` | How `na` in the input is handled |
| `[reference: ...]` | Equivalent function in Pine v6 / MQL5 / TA-Lib, used for matching tests |

## 2. General conventions for every function

1. **No look-ahead:** every function reads only the current bar and older bars.
2. **`na`:** a calculation involving `na` yields `na`, unless the `[na: ...]` entry says otherwise. Averaging functions skip leading `na` (warm-up starts at the first valid value). Recursive functions (EMA, RMA, KAMA...) that meet `na` **mid-series** keep the previous value (rule R, `ta.md` §0.4); `compat.pine` reproduces the Pine behavior (re-seeding with an SMA).
3. **Length:** `len` is a `simple int` and ≥ 1 (some functions require ≥ 2, stated explicitly). A wrong value is compile error `GLT-E0210`; if it is only known at run time, error `GLT-E0211`.
4. **Deterministic:** formulas are written in the exact accumulation order used in these files; two conforming implementations must produce identical results bit for bit.
5. **Units:** the "Out" column gives the unit label of the result. Oscillators (RSI, Stoch, CCI, ADX...) return unitless numbers.
6. **Reference accuracy:** relative error ≤ 1e-9 against the reference value after the same number of warm-up bars; for recursive functions (EMA, RMA), measured after `max(10·len, 500)` bars.
7. **Names:** lowercase with underscores. Optional parameters with defaults are written with `=`.

## 3. Library-specific error codes

The full error registry for the whole specification set: [error-codes.md](error-codes.md). The table below lists only the codes shared across the library.

| Code | Meaning |
| --- | --- |
| `GLT-E0210` | Invalid length parameter at compile time |
| `GLT-E0211` | Invalid parameter at run time |
| `GLT-E0212` | Parameter must be `simple` (constant across bars) |
| `GLT-E0213` | Index out of range (array, table cell, substring) |
| `GLT-E0214` | Division by zero for type `int` |
| `GLT-E0215` | Key not found in `map` |
| `GLT-E0216` | Matrix dimension mismatch |
| `GLT-E0217` | Size limit exceeded (array over 100,000 elements, string too long) |
| `GLT-E0218` | `int` overflow, or a `float` to `int` conversion outside the representable range |

## 4. Accepted conventions, applied to every file

1. **Ranges.** `a..b` is **half-open** (excludes `b`); `a..=b` **includes** `b`. Pine `for i = 0 to n` converts to `for i in 0..=n`. Tests write `forall(seed in 1..=100)` for exactly 100 cases. (In the math formulas of `ta.md`, `i = 0..len−1` is mathematical notation and includes both ends.)
2. **No `any`, `record` or `block` types.** Use instead: anonymous struct `{name: value}` (type inferred; spec §4.5); the `inputs` parameter of `run` has type `map<string, InputValue>` with `enum InputValue` covering the `input` types; "block" parameters are zero-argument lambdas `|| { ... }`. Grammar: a lambda body is an `expr` or a `block` (`grammar.ebnf`).
3. **Mid-series `na` in recursive functions** (EMA, RMA...): Glot **keeps the previous value** by default (rule R in `ta.md`); `compat.pine` reproduces the Pine behavior. Stated consistently in `ta.md`, `compatibility.md` and here.
4. **`backtest` is not a keyword.** It is the API `backtest.config(...)` and the `[backtest]` section in `glot.toml` (`ml-and-testing.md` §6).
5. **Signal export (TGS-13).** Signal messages follow the TGS-13 standard, which is published separately; this library defines only when a program emits a message, not the message format.
6. **Error codes.** `GLT-E1002` means "missing `reason`"; test codes are `GLT-E1006` to `GLT-E1009`.
7. **Day of week is ISO** (Monday = 1) in `time.*` and `session` strings; **time zones**: `time.*` defaults to `UTC`, `session(...)` defaults to the exchange time zone, the `risk` block defaults to `UTC`; state `tz` explicitly everywhere.
8. **`volume` is a unitless number** (no `qty` label); `ta` functions that accumulate volume return unitless numbers.
9. **Bare names and prefixed names.** `symbol_info(...)` and `session(...)` can also be written `data.symbol_info(...)` and `data.session(...)`; drawing functions can also be written `draw.plot(...)` and `draw.point(...)`.

## 5. Shared types: defined in one place

| Type | Where defined (other files only reference it) |
| --- | --- |
| `Bars`, `chart`, `Bars1` | `data-and-trading.md` §2.1, §2.2 |
| `Tick`, `SymbolInfo` | `data-and-trading.md` §2.3, §2.4 |
| `Session` | `data-and-trading.md` §3 |
| `OrderResult`, `Reason`, `Size`, `DistSpec` | `data-and-trading.md` §4.1, §4.3, §7 |
| `Position`, `Order`, `ClosedTrade`, `Stats` | `data-and-trading.md` §5 |
| `TradeEvent` | `data-and-trading.md` §9.4 |
| `Style`, `MaMethod`, `PriceField`, `Period`, `PivotKind`, `Bands`, `Macd`... | `ta.md` §0.1 and the function's own section |
| `price`, `money`, `qty`, `color`, `array`, `map`, `matrix`, `bytes`, `weak<T>` | `core.md` |
| `Model`, `InputValue`, `AccountSpec`, `RunResult` | `ml-and-testing.md` §1.3, §4.2 |

## 6. Principles for admitting a function to the library

- It exists in Pine v6 or MQL5 and is widely used, so the converter does not have to build it by hand.
- It has a public formula that can be verified against at least one reference source.
- No duplicate meanings: one concept, one name; Pine/MQL names stay in `compat.*`.
