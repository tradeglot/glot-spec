# Module `ta`: technical indicators

Status: full draft for review · 2026-12-02 · Part of the Glot 0.3 standard library (`README.md` in the same folder) · Accompanies `../glot-spec-0.3.md` (§4.4, §7.1, §12).

The `ta` module has 106 functions in 8 groups. Every function has a formula written in enough detail for an engineer to implement it and test it against Pine v6, MQL5 and TA-Lib. Where Pine and MT5 differ, the difference is noted in the "Notes" of each function and collected in Appendix C.

## Function index

The "Output" column gives the result unit (§0.3 explains `U` and `ΔU`). "Unitless number" is a plain `float` with no label.

| Function | Group | Output |
| --- | --- | --- |
| `ta.sma` | 1 Moving averages | `U` |
| `ta.ema` | 1 | `U` |
| `ta.rma` | 1 | `U` |
| `ta.wma` | 1 | `U` |
| `ta.vwma` | 1 | `U` |
| `ta.swma` | 1 | `U` |
| `ta.hma` | 1 | `U` |
| `ta.alma` | 1 | `U` |
| `ta.linreg` | 1 | `U` |
| `ta.linreg_slope` | 1 | `ΔU` per bar |
| `ta.dema` | 1 | `U` |
| `ta.tema` | 1 | `U` |
| `ta.t3` | 1 | `U` |
| `ta.kama` | 1 | `U` |
| `ta.zlema` | 1 | `U` |
| `ta.frama` | 1 | `px` |
| `ta.vidya` | 1 | `U` |
| `ta.ma` | 1 | `U` |
| `ta.supertrend` | 2 Trend | struct: `line` px, `dir` int |
| `ta.sar` | 2 | `px` |
| `ta.dmi` | 2 | struct: `plus`, `minus`, `adx` unitless number |
| `ta.adx` | 2 | unitless number |
| `ta.aroon` | 2 | struct: `up`, `down` unitless number |
| `ta.ichimoku` | 2 | struct (px) |
| `ta.alligator` | 2 | struct (px) |
| `ta.gator` | 2 | struct: `dist` and bool |
| `ta.rsi` | 3 Momentum/oscillators | unitless number |
| `ta.macd` | 3 | struct: `line`, `signal`, `hist` (`ΔU`) |
| `ta.osma` | 3 | `ΔU` |
| `ta.stoch` | 3 | unitless number |
| `ta.stochastic` | 3 | struct: `k`, `d` unitless number |
| `ta.stochrsi` | 3 | struct: `k`, `d` unitless number |
| `ta.cci` | 3 | unitless number |
| `ta.cmo` | 3 | unitless number |
| `ta.tsi` | 3 | unitless number |
| `ta.roc` | 3 | unitless number (percent units) |
| `ta.mom` | 3 | `ΔU` |
| `ta.wpr` | 3 | unitless number |
| `ta.ao` | 3 | `dist` |
| `ta.ac` | 3 | `dist` |
| `ta.bears` | 3 | `dist` |
| `ta.bulls` | 3 | `dist` |
| `ta.demarker` | 3 | unitless number |
| `ta.rvi` | 3 | struct: `main`, `signal` unitless number |
| `ta.trix` | 3 | unitless number (percent units) |
| `ta.cog` | 3 | unitless number (position within the window) |
| `ta.tr` | 4 Volatility/bands | `dist` |
| `ta.atr` | 4 | `dist` |
| `ta.natr` | 4 | unitless number (percent units) |
| `ta.bb` | 4 | struct (px) |
| `ta.bbw` | 4 | unitless number |
| `ta.kc` | 4 | struct (px) |
| `ta.kcw` | 4 | unitless number |
| `ta.dc` | 4 | struct (px) |
| `ta.envelopes` | 4 | struct (px) |
| `ta.stdev_ma` | 4 | `dist` |
| `ta.ulcer` | 4 | unitless number (percent units) |
| `ta.chop` | 4 | unitless number |
| `ta.obv` | 5 Volume | unitless number |
| `ta.accdist` | 5 | unitless number |
| `ta.pvt` | 5 | unitless number |
| `ta.nvi` | 5 | unitless number (index) |
| `ta.pvi` | 5 | unitless number (index) |
| `ta.wad` | 5 | `dist` |
| `ta.iii` | 5 | unitless number |
| `ta.wvad` | 5 | unitless number |
| `ta.mfi` | 5 | unitless number |
| `ta.cmf` | 5 | unitless number |
| `ta.chaikin` | 5 | unitless number |
| `ta.force` | 5 | `dist` (volume × price change) |
| `ta.bwmfi` | 5 | `dist` (price change / volume) |
| `ta.volumes` | 5 | struct: `value` unitless number, `rising` bool |
| `ta.vwap` | 5 | struct (px) |
| `ta.pivothigh` | 6 Price structure | `U`, with confirmation lag |
| `ta.pivotlow` | 6 | `U`, with confirmation lag |
| `ta.pivots` | 6 | struct (px) |
| `ta.fractals` | 6 | struct (px), with confirmation lag |
| `ta.zigzag` | 6 | struct, with confirmation lag |
| `ta.heikin_ashi` | 6 | struct `Bars` (px) |
| `ta.stdev` | 7 Statistics | `ΔU` |
| `ta.variance` | 7 | unitless number (squared unit) |
| `ta.dev` | 7 | `ΔU` |
| `ta.correlation` | 7 | unitless number (−1 to 1) |
| `ta.median` | 7 | `U` |
| `ta.mode` | 7 | `U` |
| `ta.percentile_linear_interpolation` | 7 | `U` |
| `ta.percentile_nearest_rank` | 7 | `U` |
| `ta.percentrank` | 7 | unitless number (0 to 100) |
| `ta.range` | 7 | `ΔU` |
| `ta.sum` | 7 | `U` (does not accept `px`) |
| `ta.change` | 8 Series utilities | `ΔU` |
| `ta.cum` | 8 | `U` (does not accept `px`) |
| `ta.cross` | 8 | `bool` |
| `ta.crossover` | 8 | `bool` |
| `ta.crossunder` | 8 | `bool` |
| `ta.rising` | 8 | `bool` |
| `ta.falling` | 8 | `bool` |
| `ta.highest` | 8 | `U` |
| `ta.lowest` | 8 | `U` |
| `ta.highestbars` | 8 | `int` |
| `ta.lowestbars` | 8 | `int` |
| `ta.barssince` | 8 | `int?` |
| `ta.valuewhen` | 8 | `T?` |
| `ta.max_all` | 8 | `U` |
| `ta.min_all` | 8 | `U` |
| `ta.fixnan` | 8 | `U` |

There is no `ta.new_period`: calendar and session periods use `time.change(tf, tz)` (see `core.md` §5.6) and `session.is_first_bar(s)` (see `data-and-trading.md`) (decision 1.9).

The names `hull`, `cross`, `trix` and `kama` from the original brief are placed as follows: `hull` is `ta.hma` (one concept, one name); `ta.cross`, `ta.trix` and `ta.kama` have their own entries. The MQL5 indicators are listed in Appendix A together with the matching Glot function.

## 0. Conventions specific to the `ta` module

This part supplements `README.md` §1 and §2. Where they conflict, the "Notes" of each function win.

### 0.1 Signatures and the implicit bars

- The built-in series `open high low close volume time` follow `data-and-trading.md` §1.1: prices are `px`; `volume` is a **unitless number** (`series<float>`), not labeled `qty` (tick volume of forex/CFD is not a `qty`).
- Functions that need several bar columns (ATR, Stochastic, ADX, ...) read `high`, `low`, `close`, `volume` of the running symbol and timeframe (inside an `each` block, of symbol `s`). To read another source, pass the last parameter `bars`, of type `Bars`. **The `Bars` type and the `chart` value are defined in exactly one place, `data-and-trading.md` §2.1**; the `ta` module only uses its fields `open high low close volume time`.
- `chart` is the `Bars` value of the running symbol and timeframe. Every `bars: Bars = chart` parameter is optional and always last. The result of `ta.heikin_ashi()` can be passed straight into `bars` (for example `ta.atr(14, bars = ha)`).
- A function that takes `src` has `src` as a required parameter, unless the signature shows `= value`.
- A function that returns several values returns a struct with named fields; each field is a `series`. Shared structs:

```glot
struct Macd<D>      { line: series<float<D>>, signal: series<float<D>>, hist: series<float<D>> }
struct Bands<U>     { basis: series<float<U>>, upper: series<float<U>>, lower: series<float<U>> }
struct Stoch        { k: series<float>, d: series<float> }
struct Dmi          { plus: series<float>, minus: series<float>, adx: series<float> }
struct Aroon        { up: series<float>, down: series<float> }
struct Rvi          { main: series<float>, signal: series<float> }
struct Supertrend   { line: series<float<px>>, dir: series<int> }
```

Per-function structs (`Ichimoku`, `Alligator`, `Gator`, `Pivots`, `Fractals`, `ZigZag`) are defined in the entry of the function. The shared types `Style`, `MaMethod`, `PriceField`, `PivotKind` are defined in this file (§0.1 and the entry of the first function that uses them); elsewhere they are only referenced.

The math notation `i = 0..len−1` (and similar) in the formulas below is an interval **including both ends**, by mathematical habit. In Glot code, `a..b` is half-open and `a..=b` includes `b` (spec §6).

- The parameter `style: simple Style = pine` appears on functions where Pine and MT5 differ materially. `enum Style { pine, mt5 }`. The default is `pine` (which is also the TA-Lib approach in most cases). `style = mt5` reproduces the calculation of the built-in MQL5 indicator exactly. Functions converted from MQL5 through `compat.mql5` always pass `style = mt5`.
- `enum MaMethod { sma, ema, smma, lwma }` is the four average types of `iMA` (`smma` = `ta.rma`, `lwma` = `ta.wma`).
- MQL5 has the parameters `ma_shift` and `shift` (shifting the drawn line). The `ta` module has none; shifting a line is the job of `plot(x, offset = n)`. A value at an older bar is read with `x[n]`. Exceptions: Alligator and Ichimoku (§2), because the shift is part of the indicator definition.

### 0.2 MQL5 applied price

| MQL5 | Glot |
| --- | --- |
| `PRICE_CLOSE` | `close` |
| `PRICE_OPEN` | `open` |
| `PRICE_HIGH` | `high` |
| `PRICE_LOW` | `low` |
| `PRICE_MEDIAN` | `hl2` |
| `PRICE_TYPICAL` | `hlc3` |
| `PRICE_WEIGHTED` | `(high + low + 2 * close) / 4` (often called `hlcc4`) |

### 0.3 Units in signatures

- `U` is a unit-label type variable: an averaging function that takes `px` returns `px`.
- `ΔU` is "the difference of `U`": `Δpx = dist`, `Δdist = dist`, `Δqty = qty`, `Δ(unitless number) = unitless number`. `ta.change(close)` returns `dist`.
- The formulas in this file are written with unitless numbers for readability, without labels. The label of the result comes from the signature. Internally, the implementation computes in `float` and then assigns the label; this does not violate `GLT-E0801` because library functions are allowed a controlled escape from labels.
- Volume (`volume`) is a unitless number. Functions that accumulate volume (`obv`, `accdist`, `pvt`, `wvad`, `chaikin`) return a unitless number. Functions that multiply volume by a price change (`force`) or divide a price change by volume (`bwmfi`) return `dist`; the quotient in `iii` is a unitless number.
- Oscillator functions (RSI, Stoch, CCI, ADX, MFI, WPR, ...) return a unitless number. `ta.roc`, `ta.trix`, `ta.natr`, `ta.ulcer` return a unitless number in percent units (for example `1.5` means 1.5%); this is not the `pct` label.
- A parameter of type `pct` accepts percent literals such as `0.1%`.
- `ta.sum` and `ta.cum` do not accept a `px` series (adding a price to a price is error `GLT-E0801`). To sum prices, compute on `dist` or use `.raw`.

### 0.4 `na`, warm-up and division by 0

Three kinds of `na` handling, written in the `[na: ...]` tag:

| Tag | Meaning |
| --- | --- |
| `[na: W]` | Window function. If any value in the window is `na`, the result is `na`. A window with fewer than `len` bars is also `na` |
| `[na: R]` | Recursive function (EMA, RMA, KAMA, ...). A leading `na` in the series is skipped: the function starts from the first valid value. A mid-series `na`: the state is kept and the result equals the previous value (**rule R**, accepted: this is the Glot default; `compat.pine` reproduces the Pine behavior, re-seeding with an SMA after an `na`; see `README.md` §2 and `compatibility.md`) |
| `[na: C]` | Accumulating function (`cum`, `obv`, ...). An `na` input counts as no contribution: the total is unchanged |

- `[warmup: N]` is the number of leading bars that return `na` when the data has no `na`. The first valid bar has index `N` (counting from 0).
- **Division by 0:** if the formula states a replacement value (for example RSI when there are no down moves), use it. Otherwise, a zero denominator gives `na`. Glot has no infinity and no observable NaN (core §1.4), so neither is ever returned.
- **Fixed summation order (deterministic, README §2.4):** every sum and average over a window is added from the oldest bar to the newest, recomputing the whole window on each bar. No sliding sums of the "add the new bar, subtract the old bar" kind, because rounding error makes the bits differ between implementations. An incremental implementation is valid only if it can be proven bit-identical to the recompute method. Fused multiply-add (FMA) is forbidden (spec §12).
- **Default recursive seeding (`style = pine`):** the SMA of the first `len` valid values is placed at bar number `len`; after that, recursion. Many nested functions (DEMA, TEMA, T3, TSI) seed each layer separately.
- For a function with several recursive layers, `[warmup]` is the sum of the delays of the layers.
- The smoothing factor is computed in exactly this order, with no equivalent rewrites: `a = 2.0 / (len + 1)` then `a * x + (1.0 - a) * prev` (EMA); `a = 1.0 / len` then the same form (RMA).

### 0.5 Look-ahead functions and confirmation lag

A function whose result is known only after a few bars (`ta.pivothigh`, `ta.pivotlow`, `ta.fractals`, `ta.zigzag`) carries the tag `[confirmation lag: N bars]`. Three common rules:

1. The value appears at the confirmation bar `t` and belongs to the event bar `t − N`. The program never sees it earlier.
2. In `strategy` and `expert`, drawing or placing orders "backward" at bar `t − N` is not allowed. Use the value at `t` (the confirmation bar) as the signal time. The repaint detection tool (spec §18) treats any order that references a bar before the confirmation bar as an error.
3. In `indicator`, drawing backward with `plot(x, offset = -N)` is allowed, but the chart shows the label "drawn backward".

This keeps the function compliant with README §2.1 (no look-ahead): the value at `t` depends only on bars `≤ t`.

---

## Section files

Each section lives in its own file so agents can read one part at a time.

- [1. Moving averages](ta/01-moving-averages.md)
- [2. Trend](ta/02-trend.md)
- [3. Momentum and oscillators](ta/03-momentum-and-oscillators.md)
- [4. Volatility and bands](ta/04-volatility-and-bands.md)
- [5. Volume](ta/05-volume.md)
- [6. Price structure](ta/06-price-structure.md)
- [7. Statistics](ta/07-statistics.md)
- [8. Series utilities](ta/08-series-utilities.md)
- [Appendix A: MQL5 built-in indicators to Glot](ta/appendix-a-mql5-built-in-indicators-to.md)
- [Appendix B: Pine v6 to Glot](ta/appendix-b-pine-v6-to-glot.md)
- [Appendix C: Pine vs MT5 differences and what Glot chooses](ta/appendix-c-pine-vs-mt5-differences-and.md)
- [Appendix D: Sample test vectors](ta/appendix-d-sample-test-vectors.md)
- [Appendix E: Open items](ta/appendix-e-open-items.md)
