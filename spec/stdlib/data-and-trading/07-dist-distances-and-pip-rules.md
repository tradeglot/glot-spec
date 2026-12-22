# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 7. `dist`: distances and pip rules

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 7. `dist`: distances and pip rules

`dist` is a family of functions that build `dist`-labeled values (price distance, always positive). Used for `sl`, `tp`, `trailing`, `break_even`, `max_slippage`, `risk.max_spread`. Any `dist`-labeled expression (for example `range * 2`, `ta.atr(14) * 1.5`) can be used directly in those places (spec §9.3).

### 7.1 Builders

```
fn dist.price(x: float<px-diff> | float) -> DistSpec
fn dist.points(n: float) -> DistSpec
fn dist.pips(n: float) -> DistSpec
fn dist.atr(len: simple int = 14, mult: float = 1.0, tf: timeframe = timeframe) -> DistSpec   [stateful]
fn dist.pct_of_price(p: float<pct>) -> DistSpec
fn dist.r(n: float) -> DistSpec           // also written r(n)
   [reference: Pine v6 strategy.exit(loss/profit measured in ticks) · MQL5 _Point, SYMBOL_POINT, iATR]
```

| Function | Meaning | Input unit | Converts to price |
| --- | --- | --- | --- |
| `dist.price(x)` | Distance in the symbol's price units | price | `x` |
| `dist.points(n)` | `n` steps of the symbol's `point` (like MQL5's `_Point`) | number of points | `n × point` |
| `dist.pips(n)` | `n` pips (§7.5) | number of pips | `n × pip` |
| `dist.atr(len, mult, tf)` | `mult` times the ATR of `len` bars of timeframe `tf` | multiple | `mult × ATR[1]` (ATR of the most recently **closed** bar) |
| `dist.pct_of_price(p)` | Percentage of the **entry price** (or the current price before a fill) | `pct` | `p × price` |
| `dist.r(n)` | `n` times the **initial risk** (R) | multiple | `n × |entry price - initial SL|` |

- `dist.price` accepts a `dist`-labeled number or a unitless number (understood as price). `dist.price(1.5)` on XAUUSD = 1.50 USD.
- `dist.points(n)`, `dist.pips(n)`: `n` can be decimal (`dist.pips(2.5)`).
- `dist.atr`: `len` must be `simple` (`GLT-E0212`). If `tf` is larger than the program timeframe, it uses the ATR of the **closed** higher-timeframe bar (as in 2.6). Each call site has its own state: call outside a branch (`GLT-E0201`) or use it directly as a parameter of `trade.*` (the compiler hoists it out of the branch during analysis; if it sits inside an `if` and computes ATR, compute it outside first with `let a = ta.atr(14)` and then `dist.price(a * 1.5)`).
- `dist.r(n)`:
  - Meaningful only in `tp`, `trailing.start`, `break_even.at` of an order that has `sl`. Used elsewhere (for example as `sl`): `GLT-E0313`.
  - `R` is the distance from the expected entry price to the order's **initial** `sl`. `tp = r(2)` places TP at twice the SL distance from the entry price.
  - In `trade.modify` for an open position: use the original `position.initial_risk` / `initial_sl`, not the current SL.
- `dist.pct_of_price(p)` with `p ≥ 100%`: `GLT-E0211`.

### 7.2 `.value` and conversions

```
fn DistSpec.value(ctx: price = close) -> float<dist>       // convert to price at the time of evaluation
fn DistSpec.in_points() -> float
fn DistSpec.in_pips() -> float
```

**Implicit lift.** Where a `float<dist>` is needed (parameters `risk.max_spread`, `max_slippage`, `spread.fixed`, `slippage.fixed`, `spread.from_data`, addition `px + ...`), a `DistSpec` that does not depend on the order (`dist.price`, `dist.points`, `dist.pips`, `dist.atr`) is implicitly lifted with `.value`. `dist.r` and `dist.pct_of_price` need order context, so they cannot be implicitly lifted outside `sl`, `tp`, `trailing`, `break_even`.

- `.value` evaluates the `DistSpec` into a `dist`-labeled number right now: `dist.atr(14, 1.5).value` is `1.5 × ATR[1]`. For `dist.pct_of_price` it uses `ctx` (default `close`) as the base price. For `dist.r(n)`: error `GLT-E0313` outside an order context.
- `.in_points()`, `.in_pips()` return unitless numbers (no label).
- A `dist`-labeled expression (such as `high - low`) converts to a `DistSpec` with `dist.price(x)`. Conversely, a `DistSpec` needs `.value` before it can be used in arithmetic.
- To convert a distance back to pips or points: `(close - open) / symbol_info().pip` (the result is a unitless number).

```glot
let sl_d = dist.atr(14, 1.5)
let lot  = account.equity * 1% / (sl_d.value * symbol_info().contract_size)   // manual calculation example
trade.buy(size = risk_pct(1%), sl = sl_d, tp = r(2), reason = "demo")
```

### 7.3 Price levels

```
fn level(x: float<px>) -> StopSpec                // absolute price level
fn r(n: float) -> DistSpec                        // shorthand for dist.r
```

`level(x)` can be used for `sl` and `tp` (and for those two parameters of `trade.modify`). `trailing.start` and `be.at` accept only distances (`dist.*`, `r(n)`) or `tp_hit(n)`, not absolute levels. The name `level` is already in spec §9.3.

### 7.4 Converting `dist` to TGS-13

TGS-13 accepts positive distances with `unit` being `price`, `pip` or `atr` (with `atr_period`, `atr_timeframe`):

| You write | `unit` in TGS-13 |
| --- | --- |
| `dist.price(x)` | `price` |
| `dist.pips(n)` | `pip` |
| `dist.atr(len, mult, tf)` | `atr` (`value = mult`, `atr_period = len`, `atr_timeframe = tf`) |
| `dist.points(n)`, `dist.pct_of_price(p)` | Converted to `price` at emit time |
| `dist.r(n)` | Converted to `price` at emit time |
| `level(x)` | Converted to a `price` distance from the reference price |

### 7.5 Pip rules

`pip` is taken from the **catalog** (`symbol_info().pip`) when present. When the catalog has no entry, the runtime uses the following default rules (decision 1.48). The table is only so readers know the standard values; `symbol_info().pip` always wins and is the single source for a symbol.

| Kind | Default rule | Example (`digits`, `point`) → `pip` |
| --- | --- | --- |
| Forex **5 digits** | `pip = 10 × point` | EURUSD (5, 0.00001) → 0.0001 |
| Forex 4 digits (old brokers) | `pip = point` | (4, 0.0001) → 0.0001 |
| Forex with **JPY** (3 digits) | `pip = 10 × point` | USDJPY (3, 0.001) → 0.01 |
| Forex JPY 2 digits (old brokers) | `pip = point` | (2, 0.01) → 0.01 |
| **Gold** `XAUUSD` | `pip = 0.10` (10 `point` when `point = 0.01`) | (2, 0.01) → 0.10 |
| Silver `XAGUSD` | `pip = 0.01` (10 `point` when `point = 0.001`) | (3, 0.001) → 0.01 |
| **Crypto** | No standard. Default `pip = tick_size`, with warning `GLT-W0805`; using `dist.pips` recommends `dist.price` or `dist.atr` | BTCUSDT (tick 0.01) → 0.01 |
| **Equities** | `pip = 0.01` (1 cent) when `tick_size ≤ 0.01`, otherwise `pip = tick_size` | AAPL (tick 0.01) → 0.01 |
| Indices | `pip = 1.0` index point | US30 → 1.0 |

Notes:

1. The rules follow the most common practice; brokers may differ (some treat gold 1 pip = 0.01). The catalog is where it is settled; differences between brokers are handled by per-symbol mapping.
2. The same pip value for every broker of one **canonical symbol**: the catalog stores one `pip` for `TG:FX:XAUUSD`, not per broker, so `dist.pips(20)` gives the same result at every broker (spec §0).
3. Money value of one pip: `symbol_info().tick_value × (pip / tick_size)` for 1 `qty`.
4. A new symbol with no `pip` in the catalog uses the default rule, and a program using `dist.pips` gets warning `GLT-W0805`.
5. **No asset class** (a run on data with no catalog entry, `ml-and-testing.md` §6.2; decision 1.96): the kind rules above cannot be chosen. If the run's symbol settings give a `pip`, it is used with no warning; otherwise `pip = tick_size` and a program using `dist.pips` gets `GLT-W0805`.

---
