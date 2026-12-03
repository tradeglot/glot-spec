# Module `ta`: technical indicators: 6. Price structure

Part of [ta.md](../ta.md) (index, conventions and contents).

## 6. Price structure

The first four functions of this group (`pivothigh`, `pivotlow`, `fractals`, `zigzag`) have a confirmation lag. Read §0.5 first.
### ta.pivothigh

```
fn ta.pivothigh(src: series<float<U>>, left: simple int, right: simple int) -> series<float<U>>
fn ta.pivothigh(left: simple int, right: simple int, bars: Bars = chart) -> series<float<px>>           // src = high
[stateful] [warmup: left+right] [confirmation lag: right bars] [na: W] [reference: Pine ta.pivothigh · MQL5: no built-in (iFractals is the case left = right = 2) · TA-Lib: none]
```

Formula: set `p = t − right` (the candidate bar):

```
pivothigh_t = src_p    if  src_p > src_{p−j} for all j = 1..left     (left: strictly greater)
                       and src_p ≥ src_{p+j} for all j = 1..right    (right: greater or equal)
            = na       otherwise
```

Notes: **Has a confirmation lag.** The high at bar `p` is only known once `right` bars have closed after it; the value appears at bar `t = p + right`, and only at that bar (other bars are `na`). The program must not draw or enter at bar `p` (§0.5). To get the index and time of the high: `bar_index − right` and `time[right]`. `left` and `right` must be ≥ 1 (error `GLT-E0210`). When a run of bars has equal highs, only the first bar of the run (the oldest) becomes the pivot because the left rule is "strictly greater" and the right rule is "greater or equal". How Pine handles equal values has not been verified by the author against the source (verify in conformance, decision 2.3; see `decisions.md`, group 2).

### ta.pivotlow

```
fn ta.pivotlow(src: series<float<U>>, left: simple int, right: simple int) -> series<float<U>>
fn ta.pivotlow(left: simple int, right: simple int, bars: Bars = chart) -> series<float<px>>            // src = low
[stateful] [warmup: left+right] [confirmation lag: right bars] [na: W] [reference: Pine ta.pivotlow · MQL5: no built-in · TA-Lib: none]
```

Formula: symmetric to `ta.pivothigh` (`p = t − right`):

```
pivotlow_t = src_p   if  src_p < src_{p−j} for all j = 1..left  and  src_p ≤ src_{p+j} for all j = 1..right
           = na      otherwise
```

Notes: Has a confirmation lag of `right` bars, like `ta.pivothigh`.

### ta.pivots

```
enum PivotKind { traditional, fibonacci, woodie, classic, demark, camarilla }

fn ta.pivots(kind: simple PivotKind = traditional, anchor: series<bool> = time.change(D1, symbol_info().tz), bars: Bars = chart) -> Pivots
[stateful] [warmup: until the end of the first period] [na: W] [reference: Pine ta.pivot_point_levels · MQL5: no built-in · TA-Lib: none]
```

```glot
struct Pivots {
    pp: series<float<px>>
    r1: series<float<px>>,  r2: series<float<px>>,  r3: series<float<px>>,  r4: series<float<px>>,  r5: series<float<px>>
    s1: series<float<px>>,  s2: series<float<px>>,  s3: series<float<px>>,  s4: series<float<px>>,  s5: series<float<px>>
}
```

Formula: at a bar with `anchor = true` (the start of a new period), take `H`, `L`, `C`, `O` of the **period that just ended** (the period's high, low, close, open), compute the set of levels and hold it for the whole new period. Let `R = H − L`. A field that does not exist in the chosen kind is `na`.

| Kind | Levels |
| --- | --- |
| `traditional` | `PP = (H+L+C)/3` · `R1 = 2·PP − L` · `S1 = 2·PP − H` · `R2 = PP + R` · `S2 = PP − R` · `R3 = H + 2·(PP − L)` · `S3 = L − 2·(H − PP)` |
| `fibonacci` | `PP = (H+L+C)/3` · `R1 = PP + 0.382·R` · `R2 = PP + 0.618·R` · `R3 = PP + 1.000·R` · `S1 = PP − 0.382·R` · `S2 = PP − 0.618·R` · `S3 = PP − 1.000·R` |
| `woodie` | `PP = (H + L + 2·C)/4` · `R1 = 2·PP − L` · `S1 = 2·PP − H` · `R2 = PP + R` · `S2 = PP − R` · `R3 = H + 2·(PP − L)` · `S3 = L − 2·(H − PP)` · `R4 = R3 + R` · `S4 = S3 − R` |
| `classic` | `PP = (H+L+C)/3` · `R1 = 2·PP − L` · `S1 = 2·PP − H` · `R2 = PP + R` · `S2 = PP − R` · `R3 = PP + 2·R` · `S3 = PP − 2·R` · `R4 = PP + 3·R` · `S4 = PP − 3·R` |
| `demark` | `X = C < O ? H + 2·L + C : C > O ? 2·H + L + C : H + L + 2·C` · `PP = X/4` · `R1 = X/2 − L` · `S1 = X/2 − H` |
| `camarilla` | `PP = (H+L+C)/3` · `R1 = C + 1.1·R/12` · `R2 = C + 1.1·R/6` · `R3 = C + 1.1·R/4` · `R4 = C + 1.1·R/2` · `R5 = (H/L)·C` · `S1 = C − 1.1·R/12` · `S2 = C − 1.1·R/6` · `S3 = C − 1.1·R/4` · `S4 = C − 1.1·R/2` · `S5 = C − (R5 − C)` |

Notes: Uses data of the previous period, so there is no look-ahead. Before the end of the first period, every field is `na`. `anchor` defaults to the start of the day (`time.change(D1, symbol_info().tz)`); pass `time.change(W1, tz)` or `time.change(MN1, tz)` for weekly and monthly pivots. The values `H`, `L`, `C`, `O` come from the bars of the previous period in the data of `bars` (for a symbol that trades 24/5, the day follows the exchange time zone, `symbol_info().tz`; see `core.md` §5.6). The names and formulas of the kinds follow the common pivot formula sets (Floor/Traditional, Fibonacci, Woodie, Classic, DeMark, Camarilla); the far levels (`R4`, `R5`, `S4`, `S5`) and the `woodie` variant have differing sources (verify in conformance, decision 2.15; see `decisions.md`, group 2). Pine `ta.pivot_point_levels` returns an array; Glot returns a struct with named fields.

### ta.fractals

```
fn ta.fractals(left: simple int = 2, right: simple int = 2, bars: Bars = chart) -> Fractals
[stateful] [warmup: left+right] [confirmation lag: right bars] [na: W] [reference: Pine: ta.pivothigh/ta.pivotlow(2, 2) · MQL5 iFractals · TA-Lib: none]
```

```glot
struct Fractals {
    up:   series<float<px>>    // price of the high fractal, at the confirmation bar; na if none
    down: series<float<px>>    // price of the low fractal
}
```

Formula: `up = ta.pivothigh(high, left, right)`, `down = ta.pivotlow(low, left, right)`.

Notes: **Has a confirmation lag of `right` bars** (default 2). Bill Williams' fractal is five bars with the middle bar the highest (or lowest). It differs from `iFractals` in two ways: (1) `iFractals` marks the middle bar itself, that is, it marks 2 bars back, which is a way of reading history and not the moment the program knows; Glot marks at the confirmation bar. The Glot value at the confirmation bar equals the value `iFractals` records for bar `t − right`, and `compat.mql5` shifts back `right` bars when needed. (2) With several equal highs, MT5 accepts a few more patterns with equal bars; Glot follows the `ta.pivothigh` rule ("strictly greater" on the left). The details of the MT5 equal-bar patterns have not been cross-checked (verify in conformance, decision 2.4; see `decisions.md`, group 2).

### ta.zigzag

```
fn ta.zigzag(deviation: series<pct>, bars: Bars = chart) -> ZigZag
fn ta.zigzag(deviation: series<float<dist>>, bars: Bars = chart) -> ZigZag
[stateful] [warmup: 1] [confirmation lag: variable, until price reverses by enough deviation] [na: W] [reference: Pine: no built-in · MQL5: no built-in (the MetaQuotes sample ZigZag is a custom indicator that repaints) · TA-Lib: none]
```

```glot
struct ZigZag {
    pivot:      series<float<px>>?   // price of the pivot just confirmed at this bar; na if this bar confirms nothing
    pivot_bar:  series<int>?         // bar_index of the bar holding the pivot (always ≤ the current bar)
    pivot_high: series<bool>         // true if the pivot just confirmed is a high, false if it is a low
    dir:        series<int>          // +1 the current leg is going up, −1 going down, 0 undetermined
    leg_ext:    series<float<px>>?   // TEMPORARY extreme of the current leg, unconfirmed, may be pushed further
}
```

Formula: ZigZag by minimum deviation (`deviation`, a percent or a price distance; may be a series, for example `ta.atr(14) * 2`). Let `thr_up(x) = x·(1 + dev)` or `x + dev`, `thr_dn(x) = x·(1 − dev)` or `x − dev` (depending on the type of `dev`, taking `dev` at the bar under consideration). State: `dir`, `ext_hi` and `ext_hi_bar`, `ext_lo` and `ext_lo_bar`. Bar 0: `ext_hi = high_0`, `ext_lo = low_0`, `dir = 0`. For each bar `t ≥ 1`:

```
dir = 0:
    update ext_hi if high_t > ext_hi;  update ext_lo if low_t < ext_lo      // with the bar index
    up   = high_t ≥ thr_up(ext_lo);   down = low_t ≤ thr_dn(ext_hi)
    if up and not down: confirm LOW (ext_lo, ext_lo_bar);   dir = +1;  ext_hi = high_t, ext_hi_bar = t
    if down and not up: confirm HIGH (ext_hi, ext_hi_bar);  dir = −1;  ext_lo = low_t,  ext_lo_bar = t
    (if both are true, wait for the next bar)
dir = +1:
    if high_t > ext_hi: ext_hi = high_t, ext_hi_bar = t
    if low_t ≤ thr_dn(ext_hi): confirm HIGH (ext_hi, ext_hi_bar); dir = −1; ext_lo = low_t, ext_lo_bar = t
dir = −1:
    if low_t < ext_lo: ext_lo = low_t, ext_lo_bar = t
    if high_t ≥ thr_up(ext_lo): confirm LOW (ext_lo, ext_lo_bar); dir = +1; ext_hi = high_t, ext_hi_bar = t
```

`pivot`, `pivot_bar`, `pivot_high` are written at the confirmation bar; `leg_ext` is `ext_hi` (when `dir = +1`) or `ext_lo` (when `dir = −1`), and `na` when `dir = 0`.

Notes: **Has a non-fixed confirmation lag.** A high is confirmed only once price has reversed by `deviation` from that high; this can take 1 bar or several dozen bars. A confirmed pivot never changes or disappears (no repaint). The leg in progress (`leg_ext`) is only a temporary estimate and must not be used as an entry signal; in `strategy`, use only `pivot` and `pivot_bar` at the confirmation bar, and do not place an order "at bar `pivot_bar`" (§0.5). The MetaQuotes sample ZigZag (parameters `Depth`, `Deviation`, `Backstep`) recomputes the last pivots as new bars arrive, that is, it repaints, so `ta.zigzag` does not reproduce it; this function matches the idea but not point by point. The `Backstep` and `Depth` parameters do not exist in Glot.

### ta.heikin_ashi

```
fn ta.heikin_ashi(bars: Bars = chart) -> Bars
[stateful] [warmup: 0] [na: R] [reference: Pine: ticker.heikinashi() (not a ta function) · MQL5: no built-in (sample indicator Heiken_Ashi) · TA-Lib: none]
```

Formula (Munehisa Homma, modern Heikin-Ashi form):

```
ha_close_t = ( open_t + high_t + low_t + close_t ) / 4
ha_open_0  = ( open_0 + close_0 ) / 2
ha_open_t  = ( ha_open_{t−1} + ha_close_{t−1} ) / 2                            // t ≥ 1
ha_high_t  = max( high_t, ha_open_t, ha_close_t )
ha_low_t   = min( low_t,  ha_open_t, ha_close_t )
volume, time: kept from bars
```

Notes: The function returns a `Bars` struct so it can be passed straight into any function with a `bars` parameter (for example `ta.atr(14, bars = ta.heikin_ashi())`). `ha_open` is recursive starting from the first bar of the loaded data, so the value depends on where the history starts; the effect of the starting point halves each bar (below `1e-15` after 50 bars). Heikin-Ashi bars are not allowed to compute fill prices or SL/TP: those are prices that do not exist, and the test report is labeled "signal on Heikin-Ashi bars".

---
