# Module `ta`: technical indicators: 4. Volatility and bands

Part of [ta.md](../ta.md) (index, conventions and contents).

## 4. Volatility and bands

### ta.tr

```
fn ta.tr(handle_na: simple bool = true, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: 0 (handle_na = true) · 1 (handle_na = false)] [na: W] [reference: Pine ta.tr · MQL5: inside iATR · TA-Lib TRANGE]
```

Formula: True Range (Welles Wilder).

```
tr_t = max( high_t − low_t,  |high_t − close_{t−1}|,  |low_t − close_{t−1}| )         // t ≥ 1
tr_0 = handle_na ? high_0 − low_0 : na
```

Notes: `handle_na = true` is the Pine default for `ta.atr`. The parameterless Pine variable `ta.tr` is equivalent to `handle_na = false` (first bar `na`); TA-Lib `TRANGE` also drops the first bar. Returns `dist`.

### ta.atr

```
fn ta.atr(len: simple int = 14, style: simple Style = pine, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: len-1 (pine) · len (mt5)] [na: W] [reference: Pine ta.atr · MQL5 iATR (style = mt5) · TA-Lib ATR]
```

Formula:

```
style = pine:  atr_t = ta.rma( ta.tr(handle_na = true), len )_t                     // Wilder, SMA seed including bar 0
style = mt5:   atr_t = ta.sma( ta.tr(handle_na = false), len )_t                     // SMA of TR, bar 0 dropped
```

Notes: **MT5 `iATR` is an SMA of TR**, not a Wilder average; the two lines differ permanently by a few percent (up to tens of percent when volatility changes quickly). TA-Lib `ATR` is Wilder but seeded with the SMA of the first `len` TR values (bar 0 dropped), so it differs from Pine only in warm-up and converges after `~10·len` bars. Glot defaults to `pine`; `compat.mql5.iATR` passes `style = mt5`. Returns `dist`. It is the basis of `dist.atr(len, mult)` in orders (spec §9.3): the runtime calls `ta.atr(len)` with `style = pine`.

### ta.natr

```
fn ta.natr(len: simple int = 14, style: simple Style = pine, bars: Bars = chart) -> series<float>
[stateful] [warmup: len-1 (pine) · len (mt5)] [na: W] [reference: Pine: 100·ta.atr/close · MQL5: none · TA-Lib NATR]
```

Formula: `natr_t = 100·ta.atr(len, style)_t / close_t`.

Notes: ATR normalized by price, a unitless number in percent units; comparable across symbols with different price levels.

### ta.bb

```
fn ta.bb(src: series<float<px>>, len: simple int = 20, mult: simple float = 2.0, ma: simple MaMethod = sma, style: simple Style = pine) -> Bands<px>
[stateful] [warmup: len-1] [na: W (sma, lwma) · R (ema, smma)] [reference: Pine ta.bb · MQL5 iBands · TA-Lib BBANDS]
```

Formula:

```
basis_t = ta.ma(src, len, ma, style)_t
dev_t   = mult·ta.stdev(src, len)_t                  // population standard deviation (divide by len), around the SMA of the window itself
upper_t = basis_t + dev_t
lower_t = basis_t − dev_t
```

Notes: Pine, MT5 and TA-Lib all use the **population** standard deviation (denominator `len`, not `len − 1`), so Bollinger matches across them without needing `style`. When `ma` is not SMA, `dev` is still computed around the SMA of the window per `ta.stdev` (the Pine/TradingView and TA-Lib way); computing around `basis` itself is `ta.stdev_ma` (the `iStdDev` way). The `style` parameter is passed to `ta.ma` only when `ma = ema`. MT5 `iBands` always uses SMA.

### ta.bbw

```
fn ta.bbw(src: series<float<px>>, len: simple int = 20, mult: simple float = 2.0, ma: simple MaMethod = sma) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.bbw · MQL5: none · TA-Lib: none]
```

Formula: `bbw_t = ( upper_t − lower_t ) / basis_t` with `ta.bb(src, len, mult, ma)`; `basis = 0` gives `na`.

Notes: Band width, a unitless number (not multiplied by 100), equal to `2·mult·stdev/basis`.

### ta.kc

```
fn ta.kc(src: series<float<px>>, len: simple int = 20, mult: simple float = 2.0, use_tr: simple bool = true, range_method: simple MaMethod = ema, bars: Bars = chart) -> Bands<px>
[stateful] [warmup: len-1] [na: R] [reference: Pine ta.kc · MQL5: no built-in · TA-Lib: none]
```

Formula:

```
basis_t = ta.ema(src, len)_t
range_t = use_tr ? ta.tr(handle_na = true)_t : high_t − low_t
rma_t   = ta.ma(range, len, range_method)_t
upper_t = basis_t + mult·rma_t
lower_t = basis_t − mult·rma_t
```

Notes: Keltner Channel. Pine uses an **EMA** of TR (not the RMA of ATR), so the default is `range_method = ema`. Many other programs (and Chester Keltner's original variant) use Wilder ATR: pass `range_method = smma`. The range width has `dist`, and `basis ± dist` gives `px`.

### ta.kcw

```
fn ta.kcw(src: series<float<px>>, len: simple int = 20, mult: simple float = 2.0, use_tr: simple bool = true, range_method: simple MaMethod = ema, bars: Bars = chart) -> series<float>
[stateful] [warmup: len-1] [na: R] [reference: Pine ta.kcw · MQL5: none · TA-Lib: none]
```

Formula: `kcw_t = ( upper_t − lower_t ) / basis_t = 2·mult·rma_t / basis_t` with `ta.kc(...)`.

Notes: Keltner channel width, a unitless number.

### ta.dc

```
fn ta.dc(len: simple int = 20, bars: Bars = chart) -> Bands<px>
[stateful] [warmup: len-1] [na: W] [reference: Pine: ta.highest(high, n), ta.lowest(low, n) · MQL5: no built-in · TA-Lib: none (MAX/MIN)]
```

Formula:

```
upper_t = ta.highest(high, len)_t
lower_t = ta.lowest(low, len)_t
basis_t = ( upper_t + lower_t ) / 2
```

Notes: Donchian Channel (Richard Donchian). The window includes the current bar. "Turtle"-style breakout strategies usually compare against `upper[1]` (the boundary up to the previous bar) to avoid breaking out of themselves: `close > ta.dc(20).upper[1]`.

### ta.envelopes

```
fn ta.envelopes(src: series<float<px>>, len: simple int = 14, deviation: simple pct = 0.1%, method: simple MaMethod = sma, style: simple Style = pine) -> Bands<px>
[stateful] [warmup: len-1] [na: W (sma, lwma) · R (ema, smma)] [reference: Pine: none (build it yourself) · MQL5 iEnvelopes · TA-Lib: none]
```

Formula:

```
basis_t = ta.ma(src, len, method, style)_t
upper_t = basis_t·( 1 + deviation )
lower_t = basis_t·( 1 − deviation )
```

Notes: Percent envelope around an average. `deviation` accepts percent literals (`0.1%`, `2%`); the `deviation` parameter of `iEnvelopes` is in percent, so `compat.mql5` converts `0.1` to `0.1%`.

### ta.stdev_ma

```
fn ta.stdev_ma(src: series<float<U>>, len: simple int = 20, method: simple MaMethod = sma, style: simple Style = pine) -> series<float<ΔU>>
[stateful] [warmup: len-1 (extended by the warm-up of method)] [na: W (sma, lwma) · R (ema, smma)] [reference: Pine: none · MQL5 iStdDev · TA-Lib: none (STDDEV is the SMA version)]
```

Formula:

```
m_t = ta.ma(src, len, method, style)_t
stdev_ma_t = sqrt( ( Σ_{i=0..len−1} ( src_{t−i} − m_t )² ) / len )               // around the average m_t, denominator len
```

Notes: With `method = sma` it equals `ta.stdev(src, len)`. With EMA, SMMA, LWMA the deviation is measured around the corresponding average, exactly as MT5 `iStdDev` does. Returns `ΔU` (`dist` for `px`).

### ta.ulcer

```
fn ta.ulcer(src: series<float<px>>, len: simple int = 14) -> series<float>
[stateful] [warmup: 2·len-2] [na: W] [reference: Pine: none (build it yourself) · MQL5: none · TA-Lib: none]
```

Formula (Peter Martin and Byron McCann):

```
dd_t  = 100·( src_t − ta.highest(src, len)_t ) / ta.highest(src, len)_t              // % drawdown from the latest high, ≤ 0
ulcer_t = sqrt( ( Σ_{i=0..len−1} dd_{t−i}² ) / len )
```

Notes: The Ulcer Index measures the depth and duration of drawdowns and does not penalize upward volatility. A unitless number in percent units. `highest` equal to 0 gives `na`.

### ta.chop

```
fn ta.chop(len: simple int = 14, bars: Bars = chart) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine: none (build it yourself) · MQL5: no built-in · TA-Lib: none]
```

Formula (E. W. Dreiss), `len ≥ 2`:

```
chop_t = 100·log10( ( Σ_{i=0..len−1} ta.tr(true)_{t−i} ) / ( highest(high, len)_t − lowest(low, len)_t ) ) / log10(len)         // denominator 0 gives na
```

Notes: Choppiness Index in the range (0, 100]. Near 100: the market is moving sideways; near 0: a clear trend. Commonly used thresholds are 61.8 and 38.2.

---
