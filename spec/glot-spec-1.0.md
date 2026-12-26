# Glot Language Specification 1.0

Status: **Glot 1.0** · 2026-12 · Licensed under CC BY 4.0 (see `LICENSE` at the repository root) · What changed: §21 and the [changelog](../CHANGELOG.md)

Names, behavior and error codes are stable: every 1.x version only adds, and a program that is valid in 1.0 keeps its meaning (the promise is in the [README](../README.md#compatibility)). This text, the [grammar](grammar.ebnf) and the [standard library](stdlib/README.md) are normative together; the [decision log](stdlib/decisions.md) records why, and which few numbers are still provisional. A reference implementation runs in Glot Studio (Beta) and passes the public TGS-1 conformance suite in [TradeGlot Standards](https://github.com/tradeglot/tgs). It does not serve every part of this text yet; where the two disagree, a recorded decision settles it and one side is fixed.

**New in 1.0:** no syntax change; source files declare `glot 1.0`, and `glot 0.3` and `glot 0.2` files compile unchanged with the same meaning (decision 1.129).

**New in 0.3:** grammar fixes found by checking every example against `grammar.ebnf` (§21); `glot 0.2` files compile unchanged.

**New in 0.2:** braces and English-only keywords accepted (§2); unit-typed values and fixed-point `price`/`money` (§4.4); multi-symbol portfolios with `each` (§9.7); ONNX operator list (§10); resource limits (§13); in-language tests (§16); replay and order explanation (§17); honest backtesting (§18); portability score (§19).

## 0. Design goals

1. **Hold both Pine and MQL:** bar-by-bar execution (like Pine) and event-driven execution (like MQL) in the same language and the same library.
2. **Same code, same numbers everywhere:** deterministic on server, browser, desktop and phone.
3. **Hard to write wrong:** no look-ahead into future data in strategies, no stateful function calls inside conditional branches, no raw pointers.
4. **One order runs on every broker:** risk-based size, distance-based SL/TP.
5. **Easy for people and AI:** few keywords, explicit types, every error has a code and a suggested fix.
6. **Correct units, correct money:** the compiler knows what is a price, a distance, a percentage, money; order prices and profit/loss use fixed-point decimals.
7. **Honest and reproducible:** backtests have out-of-sample validation by default; every live order can be replayed exactly.

## 1. Files and versions

- File extension `.glot`, UTF-8 encoding.
- The first line must declare the language version: `glot 1.0` for Glot 1.0 programs. The compiler also accepts `glot 0.3` and `glot 0.2` with the same meaning; 0.3 changed only the grammar's coverage (§21) and 1.0 changes no syntax (decision 1.129). Any other version is `GLT-E0001`.
- Execution contract = source code + compiler version. When the compiler version changes, recompile and run a comparison; if the results differ, the program is not migrated automatically.

```glot
glot 1.0

indicator "Double EMA" (overlay = true)
```

## 2. Lexicon

| Item | Rule |
| --- | --- |
| Comments | `// single line`, `/* multi-line */`, `/// documentation` (goes into generated docs and editor hints) |
| Names | ASCII letters, digits, `_`; must not start with a digit; case-sensitive. Strings and comments may use any Unicode character. Unicode is not allowed in names, to avoid look-alike characters with different code points |
| Numbers | `42`, `1_000_000`, `3.14`, `1.5e-3`, percent `1.5%` (type `pct`, §4.4). A number without `%` has no unit label of its own; next to a labeled value it takes that label (§4.4, decision 1.72) |
| Strings | `"..."`, interpolation `"Price {close:.2f}"` |
| Timeframes | `M1 M3 M5 M15 M30 H1 H4 D1 W1 MN1` and `tf("90m")` |
| Durations | `30s 5m 2h 1d` |
| Colors | `#3D8BFF`, `#3D8BFF80` (with alpha), `color.up`, `color.down` |
| Blocks | Braces `{ }`; a statement ends at the end of the line. Braces are accepted (no indentation-based blocks): code pasted through chat, phones or email that loses whitespace keeps its meaning; AI generates fewer errors |
| Formatting | `glot fmt` applies one single style with no options; the editor runs it on save |

### Keywords (37)

```
glot indicator strategy expert library
input let mut var varip const fn return struct enum class interface impl
if else for in while match break continue
and or not na true false
import export use
each test
```

Keywords exist in English only, with no Vietnamese aliases: a single keyword set keeps the community and sample code from splitting, and keeps AI from getting confused. Vietnamese appears in error messages, editor hints, documentation, and in the AI that turns descriptions into code.

Word-form operators: `crosses_over`, `crosses_under`, `crosses`, `is`.

## 3. Four program kinds

| Kind | Runs when | May place orders | Replaces |
| --- | --- | --- | --- |
| `indicator` | Every bar (program body) | No | Pine `indicator`/`study`, MQL `OnCalculate` |
| `strategy` | Every bar | Yes (`trade.*`) | Pine `strategy` |
| `expert` | On `on_*` events | Yes | MQL Expert Advisor |
| `library` | Does not run by itself | No | Pine `library`, MQL Library, `.mqh` |

Program header:

```glot
strategy "Gold Breakout" (
    overlay   = true,
    timeframe = M15,          // default timeframe when running in the cloud
    fill      = mt5,          // pine | mt5   (§9.4)
    account   = netting,      // netting | hedging
    calc_on   = close         // close | tick
)
```

## 4. Data types

### 4.1 Basic types

| Type | Notes |
| --- | --- |
| `int` | 64-bit integer; overflow is a runtime error, never wraps around |
| `float` | IEEE 754 64-bit, deterministic math (§12) |
| `bool` | `true` / `false` |
| `string` | Immutable, UTF-8 |
| `bytes` | Immutable byte sequence (`len()`, `slice()`, `to_base64()`); used for binary output such as a PDF report (decision 1.8) |
| `time` | Unix milliseconds, UTC |
| `duration`, `timeframe`, `color`, `symbol` | Distinct types, no implicit conversion to numbers |
| `price` | Fixed-point decimal price, on the symbol's price step (§4.4) |
| `money` | Fixed-point decimal money, on the currency's smallest unit (§4.4) |
| `qty` | Volume (lots, contracts, coins), on the symbol's volume step |

### 4.2 Time series `series<T>`

- One value per bar. `x` or `x[0]` is the current bar, `x[1]` is the previous bar.
- A program-level variable that takes its value from a series is itself a `series`. The type is inferred and rarely needs to be written.
- History depth is inferred from the largest visible index. A dynamic index must declare a cap: `history(x, max = 500)`. The same depth limit (§13) holds for every series, inside functions too (decision 1.115).
- An index that is `na` gives `na` (`x[na]`); an `na` array index is an error instead (decision 1.111).

### 4.3 Missing value `na`

- Any `series` can carry `na` (for example an EMA before enough bars exist).
- An operation involving `na` yields `na`. A comparison with `na` yields `false`.
- Test with `x is na`. Replace with another value: `x ?? 0` (equivalent to Pine's `nz(x, 0)`).
- A non-series variable that needs `na` must declare an optional type: `var hi: float<px>? = na`.

### 4.4 Units and fixed-point decimals

Two layers, one goal: catch unit errors before running and compute money exactly to the cent.

**Layer 1: units at compile time (no runtime cost).** Every real number carries a unit label, inferred by the compiler:

| Label | Meaning | Built-in examples |
| --- | --- | --- |
| `px` | Price level | `open high low close`, `ta.ema(close, 20)`, `ta.highest(high, 10)` |
| `dist` | Price distance | `ta.atr(14)`, `high - low`, `dist.pips(20)` |
| `pct` | Percentage | `1.5%`, `risk_pct(1%)` |
| `money` | Money in the account currency | `account.equity`, `position.pnl` |
| `qty` | Volume | `position.size` |
| (no label) | Unitless number | `ta.rsi(...)`, `ta.adx(...)`, factors, ratios |

Main rules:

| Operation | Result |
| --- | --- |
| `px - px` | `dist` |
| `px ± dist` | `px` |
| `dist * number`, `dist / number` | `dist` |
| `px * number`, `px / number` | `px` |
| `dist / dist`, `dist / px` | unitless number (ratio) |
| `px / px` | unitless number |
| `px * pct` | `dist` |
| `px ± literal` (`close + 1`) | `px`: the literal is read as `dist` (decision 1.72) |
| `(px + px) / 2`, `(px + px + px) / 3`, `math.avg(px, px, ...)` | `px`: a price average (decision 1.73) |
| `px + px` not divided back, `px * px`, `px + unlabeled variable`, `px + money` | **error `GLT-E0801`** |
| Comparing with a literal (`close > 0`, `position.size == 0`) | allowed: the literal takes the other side's label (decision 1.74) |
| Comparing different labels (`close > ta.rsi(close, 14)`) | **error `GLT-E0802`** |

**Literals and averages.** A number written in the source has no unit of its own. A numeric literal (or an unlabeled numeric `input`) next to a labeled value in `+`, `-` or a comparison takes that value's label: `close + 1` adds one unit of price (a `dist`), `position.size == 0` compares quantities. Named unlabeled values and unitless results are not lifted: `close + ta.rsi(close, 14)` stays an error. Prices joined by `+` form a price sum that is only valid divided back by its weight, the number of prices (`hl2 = (high + low) / 2`); the exact rule is in [stdlib/core.md §1.2](stdlib/core/01-operators-and-type-rules.md#12-arithmetic-operators).

`ta.*` preserves labels: the average of `px` is `px`; the standard deviation of `px` is `dist`; an oscillator such as RSI is a unitless number. To strip a label (rare), write it explicitly: `x.raw` (drop the label), `as_px(x)`, `as_dist(x)`; the validation report counts the number of label escapes.

**Layer 2: fixed-point decimals at the order and money boundary.**

- Indicators compute in 64-bit `float` (fast, and matches Pine/MT5, which use `double`).
- When a value goes into an order (`level(x)`, limit/stop price, SL/TP), the runtime converts it to `price`: a 128-bit integer on the symbol's price step, rounded by the `round` rule (default nearest; SL has the option `toward_safety`, which rounds toward the smaller risk).
- Profit/loss, fees, balance, `account.*`, `position.pnl` are `money`: a 128-bit integer on the currency's smallest unit (cent, satoshi).
- No more "invalid price" errors from off-step prices, and no `NormalizeDouble` as in MQL. Profit/loss matches the broker to the cent on reconciliation.
- `money` cannot be added directly to `float`; convert with `money(x, currency)` or `.to_float()`.

```glot
let range = high[1] - low[1]                 // dist
let entry = close + range * 0.1              // px
let mid   = (high + low) / 2                 // px: a price average
let above = close + 1                        // px: the literal 1 is read as dist
let bad   = close + ta.rsi(close, 14)        // error GLT-E0801: px + unitless number
trade.buy(size = risk_pct(1%), sl = level(low[1]), tp = range * 2)   // level → price, rounded to the price step
```

### 4.5 Composite types

```glot
struct Zone { top: float, bottom: float, born: time }

enum Trend { up, down, flat }

interface Signal { fn score(self) -> float }

class Breakout impl Signal {
    level: float
    fn score(self) -> float { (close - self.level) / ta.atr(14) }
}

let zones = array<Zone>()
let last  = map<string, float>()
let m     = matrix<float>(3, 3)
```

- **Anonymous struct.** The literal `{name: value, ...}` (grammar `map_lit`) has two readings, chosen by the value types: if all values have the same type it is a `map<string, V>`; if the keys are names and the values have **different types** it is an **anonymous struct** with an inferred type (`{len: 20, sess: session("0900-1500")}` has type `{len: int, sess: Session}`), and fields are read with `.name`. When the target type is already known (a parameter, a typed variable), the target type decides, and missing fields take the default values of the target `struct`. The language has **no** `any`, `record` or `block` types: the `inputs` parameter of `run` has type `map<string, InputValue>` (§16), and a "block" parameter is a no-argument lambda `|| { ... }`.
- Generics: `fn clamp<T: Ord>(x: T, lo: T, hi: T) -> T`.
- No pointers. `class` objects are passed by reference-counted reference; there is no `null`, use `T?`.
- No multi-level inheritance: a `class` only `impl`s `interface`s. MQL5 code with inheritance is flattened by the converter through `compat/mql5`.
- Methods: a `fn` inside a `class` body whose first parameter is `self` is a method (`b.score()`); without `self` it is an associated function (`Breakout.make(...)`). Calls through an `interface` dispatch on the object's class. Rules: `stdlib/core.md` §10.2 and §10.4 (decision 1.67).

## 5. Variables and lifetime

| Declaration | Mutable | Kept across bars | Kept across ticks within a bar | Equivalent |
| --- | --- | --- | --- | --- |
| `const` | No | Yes (known at compile time) | Yes | constant |
| `let` | No | Recomputed every bar | Recomputed | ordinary Pine variable |
| `mut` | Yes | Recomputed every bar | Recomputed | `:=` variable within one bar |
| `var` | Yes | Yes, initialized once | Rolled back to the start of the bar on each tick | Pine `var` |
| `varip` | Yes | Yes | Yes, not rolled back | Pine `varip` |

```glot
var count = 0              // counts signals since the start of history
if close crosses_over ema { count += 1 }
```

An `expert` also has ordinary program-level variables (kept for the whole run), like MQL global variables.

## 6. Expressions and control flow

- Operators: `+ - * / %`, `== != < > <= >=`, `and or not`, `cond ? a : b`, `??`.
- `a crosses_over b` is true when `a[1] <= b[1] and a > b`. `crosses_under` is the opposite. `crosses` is either one.
- `if / else`, `match`, `for i in 0..n`, `for z in zones`, `while`.
- **Ranges:** `a..b` is **half-open**, excluding `b` (`0..3` covers 0, 1, 2); `a..=b` **includes** `b` (`0..=3` covers 0, 1, 2, 3). `for i in 0..n` runs exactly `n` times. Pine `for i = 0 to n` (which includes `n`) converts to `for i in 0..=n`.
- Every loop is bounded by the VM step limit (§13). A `while` loop needs a visible stop condition, otherwise the compiler warns `GLT-W0601`.

```glot
let trend = match {
    ema20 > ema50 and close > ema20 => Trend.up,
    ema20 < ema50 and close < ema20 => Trend.down,
    _                               => Trend.flat,
}
```

## 7. Functions

```glot
/// Price distance to the EMA, measured in ATR.
fn stretch(src: series<float>, len: int = 20) -> series<float> {
    (src - ta.ema(src, len)) / ta.atr(14)
}

fn half(x: float) = x / 2          // single-expression function
```

### 7.1 Stateful functions

- A function that uses `var`, `varip`, history indexes, or calls another stateful function (such as `ta.ema`) is a **stateful function**. The compiler marks it automatically.
- Each call site has its own state, as in Pine.
- **Glot rule:** calling a stateful function inside an `if` or `match` branch or a loop is error `GLT-E0201`, because the branch does not run on every bar, which leaves gaps in the function's history. Pine only warns about this. The rule also covers the right-hand side of `and`, `or` and `??`, and both branches of `?:`, since these are conditional evaluation paths with the same history-gap risk (decision 1.20). Fix: compute outside the branch and use the result inside. Code converted from Pine that deliberately relies on the old behavior is wrapped in `@conditional_state` and recorded in the conversion report.

```glot
let r = ta.rsi(close, 14)      // correct: computed on every bar
if trend == Trend.up {
    if r < 40 { ... }          // uses the result, does not call ta.rsi again
}
```

## 8. User inputs

```glot
input len    = 20    (title = "EMA length", min = 1, max = 500, group = "Trend")
input risk   = 1%    (title = "Risk per trade", min = 0.1%, max = 5%, step = 0.1%)
input sess   = session("0700-2300", tz = "Asia/Ho_Chi_Minh")
input useH4  = true
input mode   = choice("safe", "balanced", "aggressive")
input span   = choice(10, 20, 50)                  // choice takes strings or numbers of the same type
input src    = close (title = "Price source")      // price source: close, open, hl2, hlc3...
input seed   = 7 (optimize = false)                // excluded from parameter optimization
```

The type is inferred from the default value. The settings UI, range checks and parameter optimization are generated automatically from this declaration.

## 9. Data, trading, events

### 9.1 Chart data and other symbols

- Built-in series for the running symbol and timeframe: `open high low close volume time`, `hl2 hlc3 ohlc4`, `bar_index`.
- Another symbol or another timeframe:

```glot
let h4 = data.series(symbol, H4, lookahead = off)   // returns a struct with .open .high .low .close .volume .time
let dxy = data.series("TG:IX:DXY", timeframe)
```

- `lookahead = off` (default) returns only higher-timeframe bars that were **already closed** at the moment the current bar closes.
- `lookahead = on` is allowed only in `indicator`, and the chart shows a "look-ahead" label. In `strategy` and `expert` it is error `GLT-E0101`.
- Symbols follow the TradeGlot catalog (`TG:FX:XAUUSD`); `symbol` is the running symbol. The runtime converts to the broker's own symbol name automatically.

### 9.2 Drawing

`plot`, `plotshape`, `hline`, `fill`, `bgcolor`, `label`, `line`, `box`, `table`. Drawing objects have a count limit (default 500 per kind); beyond the limit the oldest is removed.

```glot
plot(ema20, "EMA 20", color = color.accent)
plotshape(buySignal, shape = triangle_up, at = below_bar, color = color.up)
```

### 9.3 `trade.*` orders

```glot
trade.buy(
    size   = risk_pct(1%),           // risk_pct | equity_pct | lots
    sl     = dist.atr(14, 1.5),      // dist.price | dist.points | dist.pips | dist.atr | level(4100.0)
    tp     = dist.atr(14, 3.0),
    type   = market,                 // market | limit | stop
    price  = na,                     // required for limit, stop; na on a market order is the same as leaving it out
    id     = "pb",
    max_slippage = dist.price(1.5),
    reason = "pullback_long"
)
trade.sell(...)
trade.modify("pb", sl = level(position.avg_price), reason = "move_to_be")   // move SL to break-even
trade.close("pb", fraction = 50%, reason = "take_half")
trade.close_all(reason = "end_of_day")
trade.cancel("pb", reason = "setup_expired")
```

- **Size:** `risk_pct(x)` is the percentage of equity lost if SL is hit (SL required). `equity_pct(x)` is the percentage of equity as notional. `lots(x)` is allowed, but the bot is marked "not portable": it cannot export TGS-13 signals (warning `GLT-W0301`).
- **Distance (label `dist`):** `dist.price(x)` in price units, `dist.points(n)` in the symbol's smallest price step (like MQL's `_Point`), `dist.pips(n)` in pips, `dist.atr(len, mult)` in ATR at the time of the order. Any expression with the `dist` label (for example `range * 2`) can be used directly for `sl`, `tp`, `max_slippage`.
- **Order kind and price:** a `limit` or `stop` order needs `price`; a `market` order takes none (`GLT-E0311`, `GLT-E0312`). Writing the literal `price = na` on a market order, as above, is the same as leaving it out. Both errors are found at compile time when `type` is a literal, and when the call runs when `type` is computed (decisions 1.109, 1.110).
- **Distance-based SL/TP** is computed from the real fill price, so it is correct on every broker even when prices differ. `level(x)` is an absolute price level.
- Read state (read-only): `position.size` (`qty`), `position.side`, `position.avg_price` (`price`), `position.pnl` (`money`), `orders`, `account.equity` (`money`), `account.currency`.
- **Order explanation:** `reason` is required for `strategy` and `expert` listed on the marketplace. The runtime automatically captures the values of the variables that led to the entry condition (§17).
- Every order produces an internal signal message. If the developer enables export, the message is sent per TGS-13.

### 9.4 Fill model

| `fill` | Market order fill | Use when |
| --- | --- | --- |
| `pine` | Next bar's open price; SL/TP checked along an assumed OHLC path, as in TradingView | Code converted from Pine, when matching TradingView numbers |
| `mt5` | Real ticks if available, or ticks simulated from M1 like the Strategy Tester, or from the bar itself when there is no M1 data (decision 1.107) | Code converted from MQL, running with real money |

Live trading always fills at the broker; `fill` affects only backtests and paper trading. The price path inside a bar, pending-order triggers, gaps and the order of fills on one bar are defined in `stdlib/data-and-trading.md` §4.17 (decision 1.60). A `limit` order or a TP reached through a gap fills at its own level with `fill = mt5` (as the MT5 Strategy Tester does) and at the gap price with `fill = pine` (decision 1.84).

Option `process_on_close` (backtest only, `fill = pine` only): `strategy (..., fill = pine, process_on_close = true)`. Market orders created on a bar fill at that bar's close. It maps Pine `process_orders_on_close` and `strategy.close(immediately = true)`; `GLT-W0201` no longer fires for these. Live trading ignores it and always fills at the broker (decision 1.10).

### 9.5 Risk gate

```glot
risk {
    max_daily_loss     = 3%
    max_open_positions = 2
    max_spread         = dist.price(0.5)
    trading_hours      = sess
}
```

The `risk` block is enforced by the runtime at the risk gate, **before** an order reaches the broker. Code cannot bypass it. A user running the bot may set tighter limits, never looser.

### 9.6 `expert` events

```glot
expert "Safe Grid" (account = hedging)

on_init            { ... }                 // once at start
on_tick(t)         { ... }                 // t.bid, t.ask, t.time
on_bar(M15)        { ... }                 // when an M15 bar closes; write several blocks for several timeframes
on_timer(every = 1m) { ... }
on_trade(ev)       { ... }                 // ev.kind: filled | partial | closed | rejected | modified | cancelled | expired | stopped_out | tp_hit
on_deinit(reason)  { ... }                 // reason: "user_stop", "error"...; the parameter may be omitted
```

`indicator` and `strategy` have no `on_*`: the program body runs on every bar (or on every tick if `calc_on = tick`).

### 9.7 Multi-symbol portfolios: `each`

```glot
strategy "Metals Basket" (
    universe = ["TG:FX:XAUUSD", "TG:FX:XAGUSD", "TG:CR:PAXGUSDT"],
    timeframe = H1,
    align = fill_forward          // fill_forward | skip | na: what to do when a symbol is missing a bar
)

risk {
    max_portfolio_risk = 3%       // total open risk across the basket
    max_open_positions = 3
}

each s in universe {
    let e = ta.ema(close, 20)     // close, ema... belong to symbol s; separate state per symbol
    if close crosses_over e and position(s).size == 0 {
        trade.buy(symbol = s, size = risk_pct(1%), sl = dist.atr(14, 2), reason = "metal_trend")
    }
}

let breadth = count(s in universe where close(s) > ta.ema(close(s), 50))   // basket-wide indicator
```

- **The chart is the clock** (decision 1.79). The program runs once per bar of the running symbol and timeframe. A universe symbol's bars at times the chart has no bar are dropped: neither the program nor the fill model sees them.
- When the chart has a bar and a universe symbol has none, `align` decides:
  - `fill_forward` (default): the symbol gets a flat bar, `open = high = low = close` = its last real close, `volume = 0`; stateful functions see it like any bar.
  - `skip`: the `each` body does not run for that symbol on that bar, its stateful functions do not advance, and `count`, `all`, `any` over the universe leave it out.
  - `na`: the body runs with `open high low close volume` equal to `na` for that symbol.
  - Before a symbol's first real bar there is nothing to repeat, so `fill_forward` behaves like `skip`.
- **Fills use real bars only.** The fill model (§9.4) checks and fills a symbol's orders only on that symbol's real bars; filled-forward and `na` bars never trigger or fill anything. A market order placed on such a bar fills on the symbol's next real bar.
- A universe symbol with no bars in the run's data range stops the run before the first bar with `GLT-R0201`.
- Using `each`, or `count`, `all`, `any` over `universe`, in a program that declares no `universe` is error `GLT-E0706`.
- Inside an `each` block, every stateful function has its own instance per symbol. Rule `GLT-E0201` still applies inside the block.
- `universe` is fixed at load time; an `expert` cannot add symbols while running. `on_tick(t)` fires for the primary symbol only; other symbols are read with `data.tick(s)` (decision 1.4).
- `universe` holds at most 3, 10 or 50 symbols at resource levels 1, 2 and 3 (§13). A literal list of more than 50 symbols is compile error `GLT-E0402`; a list above the running level's limit does not start at that level, with the same code.
- Risk limits are computed over the whole basket and enforced by the risk gate.

## 10. Machine learning (Glot ML)

```glot
const model = ml.load("gold_breakout.onnx")      // bundled in the .glotpkg, with a hash

let feats = [
    stretch(close, 20),
    ta.rsi(close, 14) / 100,
    ta.atr(14) / close,
]
let p = model.predict(feats)[0]                  // probability of a rise
if p > 0.62 and trend == Trend.up {
    trade.buy(size = risk_pct(0.5%), sl = dist.atr(14, 1.5), tp = dist.atr(14, 2.5), reason = "ml_long")
}
```

- Inference runs on the CPU inside the VM, deterministic, and counts toward the step limit.
- Only ONNX is loaded, and only operators on the allowed list. The inference core accumulates in a fixed order, so phones and servers produce the same prediction bit for bit:

  | Group | Operators |
  | --- | --- |
  | Basic | MatMul, Gemm, Add, Sub, Mul, Div, Relu, LeakyRelu, Sigmoid, Tanh, Softmax, LayerNormalization, BatchNormalization (inference), Concat, Reshape, Flatten, Gather, Slice, Clip |
  | Structural | Constant, Shape, Transpose, Unsqueeze, Squeeze, Identity, Cast (between allowed types only), Dropout (inference mode only, runs as Identity) |
  | Sequence | LSTM, GRU |
  | Convolution | Conv (1-D), MaxPool, AveragePool (1-D) |
  | Trees | TreeEnsembleClassifier, TreeEnsembleRegressor (ONNX-ML; gradient boosting models exported from LightGBM, XGBoost) |

  The structural group covers what common exporters (PyTorch, scikit-learn through skl2onnx) emit around the layers (decision 1.86).
- Random operators (RandomNormal, RandomUniform, RandomNormalLike, RandomUniformLike, Multinomial, Bernoulli, Dropout in training mode) and operators outside the list are forbidden: error `GLT-E0901` at packaging.
- Models are at most 50 MB (`model.onnx` uncompressed; the `.glotml` archive format and its caps: `stdlib/ml-and-testing.md` §1.1, decision 1.119). Float data is `float32` or `float64`; `int32` and `int64` tensors are allowed only as shapes, axes and indices (Reshape shape, Gather indices, Slice starts, ends, axes and steps, Squeeze and Unsqueeze axes, the output of Shape) and as the label output of TreeEnsembleClassifier (decisions 1.85, 1.87). Inference cost counts toward the step limit.
- No network calls, no LLM calls.
- Training is done outside Glot (Python SDK, GPU cloud); the model is then packaged together with a validation report.

## 11. Libraries, modules, compatibility

```glot
library "ema_tools" version 1.2.0
export fn ribbon(src: series<float>) -> array<series<float>> { ... }
```

```glot
import "lananh/ema_tools" @1.2 as et        // version pinned in glot.lock
let r = et.ribbon(close)
```

### 11.1 Library rules (decision 1.66)

- **Name.** `import "owner/name"` names a published library. How a project maps a name to its source (a registry or a local folder) is set in `glot.toml` and is not part of the language.
- **Versions.** `@` takes 1 to 3 numbers and means "compatible with": `@1`, `@1.2`, `@1.2.3` accept versions from `1.0.0`, `1.2.0`, `1.2.3` up to but not including `2.0.0`. Below 1.0 the second number is the limit: `@0.3` accepts `>=0.3.0 <0.4.0`. No `@` accepts any version. The version chosen is the highest that satisfies every requirement on that library in the build, direct or through other libraries; it is recorded in `glot.lock`, and a build with a lock file uses exactly the locked version. One build holds one version of each library; when no version satisfies all requirements: `GLT-E1105`. Library not found, or no published version matches: `GLT-E1101`.
- **Names.** Imported names are reached only through the alias: `et.ribbon`, `et.Zone`. The default alias is the part after the last `/` (`ema_tools`). An alias that repeats another alias, a top-level name of the file or a built-in namespace (`ta`, `math`, `data`, `trade`, ...), or the same library imported twice: `GLT-E1104`. A name the library does not `export`: `GLT-E1103`. Imports may stand anywhere at the top level; their names are visible in the whole file. Names a library imports are not re-exported.
- **What a library holds.** A `library` file holds `import`, `const`, type and `fn` declarations and `test` blocks. `export` may mark `fn`, `const`, `struct`, `enum`, `interface` and `class`. `input`, `risk`, `on_*`, `each` and top-level statements are `GLT-E1106`. `test` blocks of a library run only when the library itself is tested.
- **Cycles.** A library that imports itself directly or through other libraries: `GLT-E1102`.
- **State.** Each call site of an exported stateful function has its own state, in the importing file (§7.1). A library has no state of its own.
- The package hash covers the exact version and hash of every library in the build, so a build is reproducible.

Compatibility layer for converted code:

```glot
use compat.pine     // strategy.entry, strategy.exit, request.security, Pine-named ta.*, color.new ...
use compat.mql5     // iMA, CopyBuffer, CTrade, PositionSelect, OrderSend ...
use compat.mql4     // OrderSend, OrderClose, MarketInfo, Ask, Bid ...
```

Code that uses `compat` runs with its original meaning. The "modernize code" tool suggests gradually switching to the native API; every suggestion comes with a before-and-after comparison test.

## 12. Determinism

- `float` follows IEEE 754, round to nearest, no fused multiply-add (FMA), and no reordering of operations during optimization.
- Math functions (`math.sin`, `math.exp`, `math.log`, `math.pow` ...) use one portable software math library pinned per compiler version (the reference implementation uses a port of musl `libm`), never operating system or CPU math functions.
- There is no system clock: `time` and `timenow` are supplied by the VM per bar or tick.
- The only random numbers come from `math.random(seed)`; the same seed gives the same sequence.
- `map` iterates in insertion order.
- No file I/O, no network, no processes, no environment reads, no threads (`GLT-E0501`, decision 1.76).

## 13. Resource limits

A hosted service runs programs at one of three resource levels. Level names, prices and which level a given account gets are service policy, not part of the language.

| Limit (running in the cloud) | Level 1 | Level 2 | Level 3 |
| --- | --- | --- | --- |
| Compute steps per bar or tick | 500,000 | 2,000,000 | 10,000,000 |
| Memory per run | 64 MB | 128 MB | 512 MB |
| Maximum history of one series | 5,000 bars | 10,000 bars | 50,000 bars |
| Distinct `data.series` | 10 | 40 | 100 |
| Symbols in `universe` | 3 | 10 | 50 |
| Drawing objects per kind | 500 | 500 | 500 |
| `on_init` time | 2 seconds | 2 seconds | 5 seconds |

Running on the user's machine (desktop, browser): level 3 limits apply, because a local run uses no server capacity (decision 1.53).

**Which level a run uses (decision 1.122).** The level is a run option, never part of the program's code. Over the [Glot Engine Protocol](https://github.com/tradeglot/glot-engine-protocol) every method that compiles or runs code (`compile/check`, `compile/build`, `test/run`, `backtest/*`, `profile/run`, `replay/open`) takes an optional integer `resourceLevel`, `1`, `2` or `3`; the project's `glot.toml` may set `resource_level` in `[backtest]`. The parameter wins over `glot.toml`; with neither, the level is 3 (a local run, decision 1.53). A hosted service decides the highest level an account may use: a request for a higher level runs at that highest level, and a request for a lower one is honored, so a developer can check that a program fits level 1 or 2 before publishing it. Any other value is rejected before the run starts (`GLT-E0211` in `glot.toml`, invalid parameters over the Engine Protocol). The level changes only the limits of the table above, the threshold of `GLT-W0903` (decision 1.89) and the level named by `GLT-E0401` and `GLT-E0402`; it is not part of the run contract, and the same run at two levels gives the same results or stops with `GLT-E0401`.

The maximum history applies to every series alike: program-level series, function parameters and locals, the hidden series of `(expr)[n]`, and `history(x, max)` (`max` at most 50,000). A program whose deepest index or `history` cap is above the run's level does not start (`GLT-E0401` before the first bar); there is no smaller limit inside functions (decision 1.115).

**Limits only decide whether a program can run; they never change results.** The same code package, if it runs at two levels, gives identical results. The compiler estimates cost at compile time and emits a cost record (95th-percentile steps per bar, peak memory, and the minimum level that can run the program); a published program's listing shows the minimum level plus the two numbers. There is no new syntax in the language: cost is a build artifact, not source code (decision 1.2).

Exceeding a limit: the run stops and error `GLT-E0401` is logged with the most expensive location. A stopped live-money bot opens no new orders; open orders keep their SL/TP at the broker.

## 14. Error codes (partial)

| Code | Meaning | Suggested fix |
| --- | --- | --- |
| `GLT-E0001` | Syntax error: the source does not match the grammar (§2, `grammar.ebnf`); the message names the expected token and the position | Fix the source at the reported line and column |
| `GLT-E0002` | Unknown name (a name, a module member such as `ta.emaa`, or a named argument); the message gives the nearest known name (decision 1.77) | Use the suggested name, or declare the name |
| `GLT-E0003` | Type mismatch: the message names the expected and the found type (argument, assignment, return value, condition, operand); unit-only mismatches use `GLT-E0801` to `GLT-E0803` | Convert explicitly (`float(x)`, `int(x)`, `str.to_string(x)`) or fix the value |
| `GLT-E0101` | `lookahead = on` in `strategy`/`expert` | Use `lookahead = off` |
| `GLT-E0102` | Uses a value from a not-yet-closed higher-timeframe bar | Use `[1]` or `lookahead = off` |
| `GLT-E0201` | Stateful function called in a branch or loop | Compute outside the branch |
| `GLT-E0202` | Dynamic history index without a cap | `history(x, max = N)` |
| `GLT-E0301` | `risk_pct` without SL | Add `sl` |
| `GLT-W0301` | Uses `lots`, bot is not portable | Use `risk_pct` or `equity_pct` |
| `GLT-E0401` | VM resource limit exceeded (compute steps, memory, `on_init` time) | See the performance report |
| `GLT-E0402` | `universe` lists more symbols than the resource level allows (a literal list over 50 can never run) | Split the basket, or run at a higher resource level |
| `GLT-E0501` | Forbidden I/O: files, network, processes or native libraries, environment and identity, wall clock, `ml.load` path outside the package (full list in the registry, decision 1.76) | Remove it, or use `data.*`, `time`, `timenow` |
| `GLT-W0601` | `while` without a visible stop condition | Add a condition or use `for` |
| `GLT-E0701` | `trade.*` or a `risk` block in `indicator` | Change to `strategy` |
| `GLT-E0706` | `each` (or `count`, `all`, `any` over `universe`) in a program that declares no `universe` | Add `universe = [...]` to the program declaration |
| `GLT-E0801` | Unit error in an operation (for example `px + unitless variable`, a sum of prices not divided back) | Check the formula; strip the label explicitly if truly needed |
| `GLT-E0802` | Comparison of two values with different units | Same as above |
| `GLT-E0803` | Adding `money` and `float` | `money(x, currency)` or `.to_float()` |
| `GLT-E0901` | ONNX operator or data type outside the allowed list (including random operators, and integer tensors outside shapes, axes and indices) | Re-export the model with only allowed operators and types |
| `GLT-E0907` | Model package content unreadable or invalid: the `.glotml` archive does not follow its format, `meta.json` or `SHA256SUMS` is missing, `model.onnx` does not decode, or `meta.json` / `scaler.json` / `report.json` is not valid JSON or does not match its schema (decisions 1.90, 1.119, 1.120) | Repackage the model with the SDK |
| `GLT-E0908` | `ml.load` or `ml.scaler.load` outside the initializer of a program-level `const` or `let` (decision 1.92) | Load the model once at program level: `const model = ml.load("...")` |
| `GLT-E1001` | Marketplace product is missing `test` blocks | Add at least 3 tests (§16) |
| `GLT-W1101` | Portability score below 80 | See the portability score report (§19) |

Full list: [stdlib/error-codes.md](stdlib/error-codes.md).

**Where a diagnostic points** (decision 1.105). Every diagnostic carries a source range: the line and column of its start and of its end, 1-based, columns counted in Unicode code points (a protocol may convert them, for example to 0-based UTF-16 positions for LSP). The start depends on what the rule is about:

| The rule is about | The diagnostic starts at |
| --- | --- |
| The grammar (`GLT-E0001`) | The first token that does not fit; at end of file, the end of the file |
| An operation (a binary or unary operator: unit errors `GLT-E0801` to `GLT-E0803`, an operand type in `GLT-E0003`) | The operator token; the range covers the whole operation |
| A name (`GLT-E0002`) | The start of the unknown name; for a module member such as `ta.emaa`, the member name `emaa` |
| A call (`GLT-E0201`, `GLT-E0501`, a wrong number of arguments) | The first character of the call, that is of the callee (`ta` in `ta.ema(close, 20)`) |
| One argument, value or declaration (an argument type in `GLT-E0003`, a `risk` value, `GLT-E0101`) | The start of that argument, value or declaration; for something missing (`GLT-E0301`), the start of the call or declaration it is missing from |
| Anything else | The first character of the smallest syntax node the rule is about |

Conformance cases compare the start line and column; the end of the range is informative.

Every error has a documentation page `docs.tradeglot.com/errors/<code>` and an automatic fix suggestion for the editor and AI.

## 15. Standard library (summary)

| Module | Contents |
| --- | --- |
| `ta` | sma, ema, wma, hma, rma, vwma, vwap, rsi, macd, stoch, cci, mfi, atr, tr, bb, kc, dc, adx, dmi, supertrend, sar, ichimoku, pivots, highest, lowest, change, roc, stdev, correlation, linreg, crossover, crossunder, barssince, valuewhen |
| `math` | abs, min, max, round, floor, ceil, sqrt, pow, exp, log, sin, cos, sign, clamp, random(seed) |
| `str` | format, len, contains, split, replace, upper, lower, to_number |
| `time` | hour, minute, day, month, year, dayofweek, in_session, tz |
| `data` | series, symbol_info, session |
| `trade`, `position`, `account`, `dist` | §9.3 |
| `risk` | §9.5 |
| `ml` | load, predict, features (pre-normalized standard features) |
| `alert` | alert(message, freq) sends to the app, webhook, Telegram |
| `draw` | plot, label, line, box, table, fill |
| `units` | as_px, as_dist, money, pct, .raw (§4.4) |
| `fixture`, `expect` | simulated bars and assertions for `test` blocks (§16) |
| `log`, `backtest` | `log.info/warn/error`; `backtest.config/run/walk_forward/monte_carlo/repaint_check` (§18) |
| `replay` | replay a run (§17) |

Every `ta.*` function has a comparison test against reference values (Pine, MT5, TA-Lib) in the reference implementation's conformance suite.

## 16. In-language testing

```glot
test "no entries outside the session" {
    let bars = fixture.trend_up(200, start = "2026-01-05 02:00", tz = "Asia/Ho_Chi_Minh")
    let r = run(bars, inputs = { sess: session("0900-1500") })
    expect(r.trades.count == 0)
}

test "SL is always below the entry price for buy orders" {
    let r = run(fixture.random_walk(5_000, seed = 7))
    expect(all(t in r.trades where t.side == buy implies t.sl < t.entry_price))
}

test "matches saved real bars" {
    let r = run(fixture.load("xauusd_m15_2025q4.gcf"))
    expect_snapshot(r.trades)          // compared with the approved snapshot
}
```

- Run with `glot test`; rerun automatically on every marketplace compile.
- `run(bars, inputs = {...})`: the `inputs` parameter has type `map<string, InputValue>`; `InputValue` is the sum type of the types that `input` accepts (details in `stdlib/ml-and-testing.md` §4.2). `run(...).trades` returns `array<ClosedTrade>`, with fields such as `entry_price`, `exit_price`, `side`, `sl`, `tp`, `pnl` (decision 1.7).
- `fixture.*`: trend_up, trend_down, range, gap, spike, random_walk(seed), load(Glot Candle Format file).
- A marketplace product must have at least 3 `test` blocks, all passing (`GLT-E1001`).

## 17. Replay and order explanation

- The VM is deterministic, so a run is fully determined by: the `.glotpkg` package hash, compiler version, inputs, input data (bars, ticks, broker responses), and seed.
- The runtime writes a compact I/O log for every live-money and paper-trading run. `replay(session_id)` reruns it exactly, bar by bar or tick by tick, and every variable value can be inspected.
- Every order is stored with its `reason` and a snapshot of the variables that took part in the entry condition (the compiler finds them from the dependency tree of the `trade.*` call). The app shows "Why the bot opened this trade" without the developer writing anything extra.
- Used for: user self-checks, developer debugging, and reconciliation with the broker or a signal receiver in disputes. The log belongs to the user and is shared only with their consent.
- Retention of hosted replay logs is service policy, not part of the language; a user deletion request removes the log within 30 days unless a legal hold applies (decision 1.3).

## 18. Honest backtesting by default

- Every backtest splits the data automatically: 70% in-sample, 30% out-of-sample (adjustable). Parameter optimization sees only the in-sample part. The 70/30 split applies to every timeframe; for M1 and tick data the split is by calendar time, never by bar count (decision 1.1).
- Walk-forward validation and Monte Carlo on trade order are available.
- **Repaint detector:** runs the same code in real-time mode (tick by tick, unclosed bar) and in historical mode, and compares signals; if they differ, it reports the bar and the variable that caused the difference.
- **`backtest` is not a keyword.** Backtest configuration is the API `backtest.config(...)` or the `[backtest]` section in `glot.toml` (details in `stdlib/ml-and-testing.md` §6).
- A marketplace report must include out-of-sample numbers, the number of parameter trials, and the repaint detection result. Publishing a lone in-sample metric is not allowed.

## 19. Portability score

The compiler gives each `strategy`/`expert` a score from 0 to 100:

| Criterion | Points |
| --- | --- |
| Size by `risk_pct` or `equity_pct`, not `lots` | 30 |
| SL/TP by `dist.*` or `level` computed from data, no hard-coded numbers for one broker | 20 |
| Uses standard `TG:...` symbols, not broker-specific symbol names | 15 |
| Does not depend on broker server time (uses explicit time zones) | 10 |
| Has `max_slippage` and a `risk` block | 15 |
| Does not use `compat.*` | 10 |

The score is the sum of the criteria the program passes in full; a criterion is never split into partial points (decision 1.78):

- **Size:** every order uses `risk_pct` or `equity_pct`; one `lots(...)` loses the 30 points.
- **SL/TP:** every `sl` and `tp` given is a `dist.*` value (including `dist.points`, which follows the symbol's own price step), any expression labeled `dist`, or `level(x)` with `x` computed from data. A bare number or `level(<number literal>)` loses the 20 points.
- **Symbols:** a raw broker symbol string (`GLT-W0802`) loses the 15 points.
- **Server time:** a `time.*` call or `session(...)` without an explicit `tz` loses the 10 points.
- **Slippage and risk:** the program has a `risk` block, and every order has an effective `max_slippage`: either `max_slippage` in the `risk` block or `max_slippage` on every `trade.*` order call.
- **`compat.*`:** any `use compat.*` loses the 10 points.

Results:

- 80 points or more: can export TGS-13 signals and gets the "Runs on every broker" badge on the marketplace.
- Below 80: warning `GLT-W1101` with a list of what to fix to raise the score.

## 20. Open items

There is no open-items list in this file. Every decision, with its status, is in the decision log: [stdlib/decisions.md](stdlib/decisions.md). What a "verify" or "provisional" status means in 1.0 is decision 1.130.

## 21. Changes in 1.0 and 0.3

1.0 is 0.3 plus the decisions 1.1 to 1.130 of the [decision log](stdlib/decisions.md). It changes no syntax: the grammar was frozen in 0.3. The changelog lists the changes in meaning, all of them made before 1.0.


0.3 is 0.2 plus the fixes found in a review whose exit rule was "a parser generated from `grammar.ebnf` accepts every example in the spec". `python3 scripts/check_grammar.py` generates a parser from `grammar.ebnf` and parses every ```` ```glot ```` example under `spec/`; all 78 examples parse.

| Change | Before (0.2) | Now (0.3) |
| --- | --- | --- |
| Library version in the header | `library_version` was defined but not reachable, so `library "ema_tools" version 1.2.0` (§11) did not parse | `program_decl` accepts `version <semver>` (for `library` only, a semantic check) |
| One-line interfaces | An interface body needed a newline after every method, so `interface Signal { fn score(self) -> float }` (§4.5) did not parse | Methods are separated like struct fields: newline or comma |
| Generic constructor calls | `array<Zone>()` and `map<string, float>()` (stdlib `core`) had no grammar rule | New `generic_call`: type arguments followed by `(` |
| Take-profit levels | `r(1) @ 50%` (stdlib `data-and-trading` §4.5) used an operator missing from the grammar | New `at_expr` level: `level @ pct` gives a `TpLevel` |
| Example fix | `struct Pivots` (stdlib `ta` §6) put several fields on one line without commas | Commas added |
| Language version line | `glot 0.2` | `glot 0.3`; `glot 0.2` still accepted |
| Resource limits for local runs | §13 keyed only to hosted levels | §13 notes that local runs use the level 3 limits (decision 1.53) |
| Syntax error code | No `GLT-` code for a syntax error, although every diagnostic needs one (Engine Protocol `Diagnostic.code`) | New `GLT-E0001` (§14 and the error code registry) |

The stdlib documents were written for 0.2 and apply to 0.3 unchanged. The grammar is now frozen for Glot 1.0: a later change needs a recorded language decision (see `CONTRIBUTING.md`).

