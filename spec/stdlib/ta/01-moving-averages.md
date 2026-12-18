# Module `ta`: technical indicators: 1. Moving averages

Part of [ta.md](../ta.md) (index, conventions and contents).

## 1. Moving averages

### ta.sma

```
fn ta.sma(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.sma · MQL5 iMA(MODE_SMA) · TA-Lib SMA]
```

Formula:

```
sma_t = ( src_{t-len+1} + src_{t-len+2} + ... + src_t ) / len        // summed oldest to newest
```

Notes: Pine, MT5 and TA-Lib give the same result. The implementation recomputes the whole window (§0.4), with no sliding sum.

### ta.ema

```
fn ta.ema(src: series<float<U>>, len: simple int, style: simple Style = pine) -> series<float<U>>
[stateful] [warmup: len-1 (pine) · 0 (mt5)] [na: R] [reference: Pine ta.ema · MQL5 iMA(MODE_EMA) · TA-Lib EMA]
```

Formula:

```
a = 2 / (len + 1)
style = pine:  ema_{len-1} = SMA of the first len valid values;   ema_t = a·src_t + (1 − a)·ema_{t−1}
style = mt5:   ema_0 = src_0 (first valid value);                  ema_t = a·src_t + (1 − a)·ema_{t−1}
```

Notes: Pine and TA-Lib seed with an SMA; MT5 seeds with the first price. The two lines converge: the difference shrinks as `(1 − a)^t`, in practice below 1e-9 relative after about `10·len` bars. Glot defaults to `pine`; `style = mt5` is used by `compat.mql5`. `len ≥ 1`; `len = 1` gives `ema = src`.

### ta.rma

```
fn ta.rma(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: R] [reference: Pine ta.rma · MQL5 iMA(MODE_SMMA) · TA-Lib: Wilder smoothing inside RSI/ATR/ADX]
```

Formula:

```
a = 1 / len
rma_{len-1} = SMA of the first len valid values
rma_t = a·src_t + (1 − a)·rma_{t−1}          // equivalent to (rma_{t−1}·(len−1) + src_t) / len
```

Notes: This is Wilder-style smoothing (MT5 calls it SMMA, Welles Wilder calls it "smoothed"). Pine and MT5 both seed with an SMA, so they match. The difference is only in the last bit because MT5 writes the form `(prev·(len−1)+x)/len`. Tests match within the tolerance in README §2.6.

### ta.wma

```
fn ta.wma(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.wma · MQL5 iMA(MODE_LWMA) · TA-Lib WMA]
```

Formula:

```
wma_t = ( len·src_t + (len−1)·src_{t−1} + ... + 1·src_{t−len+1} ) / ( len·(len+1)/2 )
```

Notes: Linearly decreasing weights, the newest bar weighs the most. Summed from the oldest bar (weight 1) to the newest. All three sources match.

### ta.vwma

```
fn ta.vwma(src: series<float<px>>, len: simple int, vol: series<float> = volume) -> series<float<px>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.vwma · MQL5: no built-in · TA-Lib: none]
```

Formula:

```
vwma_t = ( Σ_{i=0..len−1} src_{t−i}·vol_{t−i} ) / ( Σ_{i=0..len−1} vol_{t−i} )      // summed oldest to newest
```

Notes: If the sum of volume in the window is 0, the result is `na`. Pine writes `sma(src·volume, len) / sma(volume, len)`; the two forms are mathematically equal, and Glot uses the form of two sums divided by each other to fix the summation order. MT5 does not have this indicator.

### ta.swma

```
fn ta.swma(src: series<float<U>>) -> series<float<U>>
[stateful] [warmup: 3] [na: W] [reference: Pine ta.swma · MQL5: none · TA-Lib: none (close to a 4th-order TRIMA)]
```

Formula:

```
swma_t = ( 1·src_{t−3} + 2·src_{t−2} + 2·src_{t−1} + 1·src_t ) / 6
```

Notes: A symmetric average with a fixed window of 4 bars, weights 1, 2, 2, 1.

### ta.hma

```
fn ta.hma(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1 + round(sqrt(len))-1] [na: W] [reference: Pine ta.hma · MQL5: none · TA-Lib: none]
```

Formula:

```
h = floor(len / 2)
s = round(sqrt(len))                      // round half up
raw_t = 2·wma(src, h)_t − wma(src, len)_t
hma_t = wma(raw, s)_t
```

Notes: Hull Moving Average (Alan Hull). `len ≥ 2`. The "hull" of MQL and the community is this same function. `raw` has label `U` because `2·wma − wma` is a weighted sum and difference whose weights add up to 1.

### ta.alma

```
fn ta.alma(src: series<float<U>>, len: simple int = 9, offset: simple float = 0.85, sigma: simple float = 6.0, floor_m: simple bool = true) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.alma · MQL5: no built-in · TA-Lib: none]
```

Formula:

```
m = floor_m ? floor(offset·(len−1)) : offset·(len−1)
s = len / sigma
w_i = exp( −(i − m)² / (2·s²) ),  i = 0..len−1          // i = 0 is the oldest bar in the window
alma_t = ( Σ_i w_i·src_{t−len+1+i} ) / ( Σ_i w_i )       // summed in increasing i
```

Notes: Arnaud Legoux Moving Average. Pine v5 always rounds `m` down; Pine v6 has a `floor` parameter (verify in conformance, decision 2.2; see `decisions.md`, group 2). Glot rounds down by default to match v5. `exp` is the pinned libm version (spec §12).

### ta.linreg

```
fn ta.linreg(src: series<float<U>>, len: simple int, offset: simple int = 0) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.linreg · MQL5: no built-in · TA-Lib LINEARREG]
```

Formula: least-squares regression over the latest `len` bars, x axis = 0 (oldest bar) to `len−1` (current bar):

```
Sx  = Σ i,   Sxx = Σ i²,   Sy = Σ y_i,   Sxy = Σ i·y_i          // y_i = src_{t−len+1+i}
b   = ( len·Sxy − Sx·Sy ) / ( len·Sxx − Sx² )                     // slope
a   = ( Sy − b·Sx ) / len                                          // intercept
linreg_t = a + b·(len − 1 − offset)
```

Notes: `offset = 0` gives the value of the regression line at the current bar. `offset > 0` takes an older point on the same line. `offset < 0` extrapolates into the future (a forecast, not look-ahead at data). `len ≥ 2`.

### ta.linreg_slope

```
fn ta.linreg_slope(src: series<float<U>>, len: simple int) -> series<float<ΔU>>
[stateful] [warmup: len-1] [na: W] [reference: Pine: none (computed from ta.linreg) · TA-Lib LINEARREG_SLOPE · MQL5: none]
```

Formula: `b` of `ta.linreg` (the slope, in `ΔU` per bar). `len ≥ 2`.

Notes: Split out so that `linreg` is not computed twice when only the slope is needed.

### ta.dema

```
fn ta.dema(src: series<float<U>>, len: simple int, style: simple Style = pine) -> series<float<U>>
[stateful] [warmup: 2·(len-1) (pine) · 0 (mt5)] [na: R] [reference: Pine: none · MQL5 iDEMA · TA-Lib DEMA]
```

Formula:

```
e1 = ta.ema(src, len, style)
e2 = ta.ema(e1, len, style)
dema_t = 2·e1_t − e2_t
```

Notes: Double EMA (Patrick Mulloy). With `style = pine`, `e2` is seeded with the SMA of the first `len` valid `e1` values. MT5 seeds each layer with the first price, so `style = mt5` has no warm-up.

### ta.tema

```
fn ta.tema(src: series<float<U>>, len: simple int, style: simple Style = pine) -> series<float<U>>
[stateful] [warmup: 3·(len-1) (pine) · 0 (mt5)] [na: R] [reference: Pine: none · MQL5 iTEMA · TA-Lib TEMA]
```

Formula:

```
e1 = ta.ema(src, len, style);  e2 = ta.ema(e1, len, style);  e3 = ta.ema(e2, len, style)
tema_t = 3·e1_t − 3·e2_t + e3_t
```

Notes: Triple EMA (Mulloy). Not `ta.trix` (TRIX is the rate of change of `e3`).

### ta.t3

```
fn ta.t3(src: series<float<U>>, len: simple int = 5, vfactor: simple float = 0.7) -> series<float<U>>
[stateful] [warmup: 6·(len-1)] [na: R] [reference: Pine: none · MQL5: no built-in · TA-Lib T3]
```

Formula: `e1 = ema(src, len)`, `e2 = ema(e1, len)`, ..., `e6 = ema(e5, len)` (each layer seeded with an SMA). With `v = vfactor`:

```
c1 = −v³
c2 = 3v² + 3v³
c3 = −6v² − 3v − 3v³
c4 = 1 + 3v + v³ + 3v²
t3_t = c1·e6_t + c2·e5_t + c3·e4_t + c4·e3_t           // c1 + c2 + c3 + c4 = 1
```

Notes: Tim Tillson T3. Summed in the order `c1, c2, c3, c4`. `vfactor` defaults to 0.7 following Tillson and TA-Lib.

### ta.kama

```
fn ta.kama(src: series<float<U>>, len: simple int = 10, fast: simple int = 2, slow: simple int = 30) -> series<float<U>>
[stateful] [warmup: len] [na: R] [reference: Pine: none · MQL5 iAMA(ama_period, fast_ma_period, slow_ma_period) · TA-Lib KAMA]
```

Formula:

```
er_t   = |src_t − src_{t−len}| / Σ_{i=0..len−1} |src_{t−i} − src_{t−i−1}|        // efficiency ratio; if the denominator is 0, er = 0
fastSC = 2 / (fast + 1);   slowSC = 2 / (slow + 1)
sc_t   = ( er_t·(fastSC − slowSC) + slowSC )²
kama_len = src_{len−1} + sc_len·(src_len − src_{len−1})                             // seed: kama_{len−1} = src_{len−1}
kama_t   = kama_{t−1} + sc_t·(src_t − kama_{t−1})
```

Notes: Kaufman Adaptive Moving Average. MQL5 calls it AMA, with default `ama_period = 9`; Glot uses 10 following Kaufman, and `compat.mql5` passes the user's exact parameters. TA-Lib `KAMA` uses `er = 1` when the denominator is 0; Glot uses `er = 0`. Uncertain point: the MT5 seed bar (verify in conformance, decision 2.8; see `decisions.md`, group 2).

### ta.zlema

```
fn ta.zlema(src: series<float<px>>, len: simple int) -> series<float<px>>
[stateful] [warmup: lag + len-1] [na: R] [reference: Pine: none · MQL5: none · TA-Lib: none]
```

Formula:

```
lag = floor((len − 1) / 2)
d_t = src_t + ( src_t − src_{t−lag} )
zlema_t = ta.ema(d, len)_t
```

Notes: Zero-Lag EMA (Ehlers and Way). `src` must be `px` or a label that survives `src + (src − src[lag])`; for `px` this operation is `px + dist = px`. A warm-up of `lag` bars for `d`, then `len − 1` bars for the EMA.

### ta.frama

```
fn ta.frama(src: series<float<px>>, len: simple int = 16, bars: Bars = chart) -> series<float<px>>
[stateful] [warmup: len-1] [na: R] [reference: Pine: none · MQL5 iFrAMA(ma_period) · TA-Lib: none]
```

Formula (`len` even, `h = len/2`):

```
N1 = ( highest(high, h)_t       − lowest(low, h)_t )       / h          // near half: bars t−h+1..t
N2 = ( highest(high, h)_{t−h}   − lowest(low, h)_{t−h} )   / h          // far half: bars t−2h+1..t−h
N3 = ( highest(high, len)_t     − lowest(low, len)_t )     / len
D  = ( ln(N1 + N2) − ln(N3) ) / ln(2)
alpha = clamp( exp(−4.6·(D − 1)), 0.01, 1 )
frama_{len−1} = src_{len−1}
frama_t = alpha·src_t + (1 − alpha)·frama_{t−1}
```

Notes: Fractal Adaptive Moving Average (Ehlers). If `N1 + N2 = 0` or `N3 = 0` (flat window, `ln` undefined) then `alpha = 1`. `len` must be even; an odd value is error `GLT-E0210`; MT5 accepts odd `len` but gets an uneven window, so `compat.mql5` emits a conversion warning (verify in conformance, decision 2.21; see `decisions.md`, group 2). The price range comes from `high`/`low` of `bars`, while `src` is only the price being smoothed.

### ta.vidya

```
fn ta.vidya(src: series<float<U>>, cmo_len: simple int = 9, ema_len: simple int = 12) -> series<float<U>>
[stateful] [warmup: cmo_len] [na: R] [reference: Pine: none · MQL5 iVIDyA(cmo_period, ema_period) · TA-Lib: none]
```

Formula:

```
a      = 2 / (ema_len + 1)
k_t    = |ta.cmo(src, cmo_len)_t| / 100
vidya_{cmo_len} = a·k·src + (1 − a·k)·src_{cmo_len − 1}          // seed with the price of the previous bar
vidya_t = a·k_t·src_t + (1 − a·k_t)·vidya_{t−1}
```

Notes: Variable Index Dynamic Average (Tushar Chande). The smoothing factor `a·k` rises when the trend is strong (large |CMO|). Uncertain point: the MT5 seed bar (verify in conformance, decision 2.8; see `decisions.md`, group 2).

### ta.ma

```
fn ta.ma(src: series<float<U>>, len: simple int, method: simple MaMethod = sma, style: simple Style = pine) -> series<float<U>>
[stateful] [warmup: len-1 (pine) · 0 (mt5, only with method = ema)] [na: W (sma, lwma) · R (ema, smma)] [reference: MQL5 iMA(ma_method) · Pine: ta.sma/ema/rma/wma]
```

Formula: dispatches to `ta.sma`, `ta.ema(style)`, `ta.rma`, `ta.wma` according to `method`.

Notes: A bridge for MQL5 code and for indicators with an "average type" parameter (Bollinger, Envelopes, Force, Chaikin, Stochastic). `style` only affects `method = ema`. The `ma_shift` parameter of `iMA` is not here (§0.1).

---
