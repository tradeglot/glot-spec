# Module `ta`: technical indicators: 3. Momentum and oscillators

Part of [ta.md](../ta.md) (index, conventions and contents).

## 3. Momentum and oscillators

### ta.rsi

```
fn ta.rsi(src: series<float<U>>, len: simple int = 14, style: simple Style = pine) -> series<float>
[stateful] [warmup: len] [na: R] [reference: Pine ta.rsi · MQL5 iRSI · TA-Lib RSI]
```

Formula:

```
chg_t  = src_t − src_{t−1}
up_t   = max(chg_t, 0);   dn_t = max(−chg_t, 0)
au_t   = ta.rma(up, len)_t;   ad_t = ta.rma(dn, len)_t               // the up, dn series start at bar 1
style = pine:  rsi = ad = 0 ? 100 : au = 0 ? 0 : 100 − 100/(1 + au/ad)
style = mt5:   rsi = ad ≠ 0 ? 100 − 100/(1 + au/ad) : (au ≠ 0 ? 100 : 50)
```

Notes: The two differ only when both averages are 0 (flat price across the whole window): Pine gives 100, MT5 gives 50. Otherwise both use Wilder smoothing, seeded with the SMA of the first `len` changes. TA-Lib seeds the same way and gives 50 on a flat window, like MT5; Glot keeps the Pine value 100 (decision 2.12). The result is in [0, 100].

### ta.macd

```
fn ta.macd(src: series<float<U>>, fast: simple int = 12, slow: simple int = 26, signal: simple int = 9, style: simple Style = pine) -> Macd<ΔU>
[stateful] [warmup: line slow-1, signal & hist slow+signal-2 (pine) · line 0, signal & hist signal-1 (mt5)] [na: R] [reference: Pine ta.macd · MQL5 iMACD · TA-Lib MACD]
```

Formula:

```
line_t   = ta.ema(src, fast, style)_t − ta.ema(src, slow, style)_t
signal_t = style = pine ? ta.ema(line, signal)_t : ta.sma(line, signal)_t
hist_t   = line_t − signal_t
```

Notes: MT5 `iMACD` uses the **SMA** of the MACD line as the signal line, while Pine and TA-Lib use an EMA; this is a real difference that persists forever rather than converging. MT5 also seeds the EMA with the first price. TA-Lib `MACD` seeds the fast EMA on the slow EMA's first bar and starts all three outputs at bar `slow + signal − 2`; its values converge with Glot's. `line` has unit `Δpx = dist` when `src` is `px`. `fast < slow` is not required.

### ta.osma

```
fn ta.osma(src: series<float<U>>, fast: simple int = 12, slow: simple int = 26, signal: simple int = 9, style: simple Style = mt5) -> series<float<ΔU>>
[stateful] [warmup: slow+signal-2 (pine) · signal-1 (mt5)] [na: R] [reference: Pine: ta.macd(...).hist · MQL5 iOsMA · TA-Lib MACD (histogram)]
```

Formula: `ta.macd(src, fast, slow, signal, style).hist`.

Notes: MT5 OsMA is the MACD histogram computed with an SMA signal line, so the default is `style = mt5` (different from the default of `ta.macd`) so that `ta.osma` always matches `iOsMA`. It is only a thin wrapper to make MQL5 code easier to convert.

### ta.stoch

```
fn ta.stoch(src: series<float<U>>, high: series<float<U>>, low: series<float<U>>, len: simple int) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.stoch · MQL5: none (it is the fast %K of iStochastic) · TA-Lib STOCHF (fastk)]
```

Formula:

```
stoch_t = 100·( src_t − lowest(low, len)_t ) / ( highest(high, len)_t − lowest(low, len)_t )     // denominator 0 gives na
```

Notes: This is the plain fast %K, unsmoothed, like Pine's `ta.stoch`. It accepts any source (for example pass RSI for all three to build Stochastic RSI). The result is in [0, 100]. The full Stochastic indicator with smoothing is `ta.stochastic`. A denominator of 0 gives `na`; TA-Lib `STOCHF` returns 0 there (decision 2.12).

### ta.stochastic

```
fn ta.stochastic(k_len: simple int = 14, smooth_k: simple int = 3, d_len: simple int = 3, d_method: simple MaMethod = sma, price_field: simple PriceField = low_high, style: simple Style = pine, bars: Bars = chart) -> Stoch
[stateful] [warmup: k: k_len+smooth_k-2 · d: k_len+smooth_k+d_len-3] [na: W] [reference: Pine: ta.sma(ta.stoch(...)) · MQL5 iStochastic(Kperiod, Dperiod, slowing, ma_method, price_field) · TA-Lib STOCH]
```

`enum PriceField { low_high, close_close }`: corresponds to MT5 `STO_LOWHIGH` and `STO_CLOSECLOSE`.

Formula: `(L, H) = price_field = low_high ? (low, high) : (close, close)`. `LL_t = lowest(L, k_len)_t`, `HH_t = highest(H, k_len)_t`.

```
style = pine:
    fast_t = 100·( close_t − LL_t ) / ( HH_t − LL_t )
    k_t    = ta.sma(fast, smooth_k)_t                               // smooth_k = 1: fast %K
style = mt5:
    k_t    = 100·Σ_{i=0..smooth_k−1}( close − LL )_{t−i} / Σ_{i=0..smooth_k−1}( HH − LL )_{t−i}
d_t = ta.ma(k, d_len, d_method)_t
```

Notes: The MT5 "slowing" does not average the fast %K values; it divides the sum of numerators by the sum of denominators (a ratio of sums). The two ways give different values when the range changes from bar to bar. The MT5 default is `5, 3, 3`; Glot defaults to `14, 3, 3` following Lane and Pine (decision 1.16); `compat.mql5` uses the MT5 defaults 5, 3, 3. `d_method` defaults to SMA like MT5 and TA-Lib. The result is in [0, 100]; a denominator of 0 gives `na` (TA-Lib `STOCH` returns 0; decision 2.12).

### ta.stochrsi

```
fn ta.stochrsi(src: series<float<U>>, rsi_len: simple int = 14, stoch_len: simple int = 14, k_smooth: simple int = 3, d_smooth: simple int = 3) -> Stoch
[stateful] [warmup: rsi_len+stoch_len-1+k_smooth-1 (k) · +d_smooth-1 (d)] [na: W] [reference: Pine: ta.stoch(ta.rsi(...)) per the TradingView sample · MQL5: none · TA-Lib STOCHRSI]
```

Formula:

```
r      = ta.rsi(src, rsi_len)
fast_t = ta.stoch(r, r, r, stoch_len)_t
k_t    = ta.sma(fast, k_smooth)_t
d_t    = ta.sma(k, d_smooth)_t
```

Notes: Chande and Kroll. Follows the TradingView sample (%K smoothed with an SMA). Mapping to TA-Lib `STOCHRSI`: with `k_smooth = 1`, `k` equals TA-Lib `fastk`; with `k_smooth = n`, `k` equals TA-Lib `fastd` with period `n` and an SMA (decision 2.19; see `decisions.md`, group 2).

### ta.cci

```
fn ta.cci(src: series<float<px>> = hlc3, len: simple int = 20) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.cci · MQL5 iCCI · TA-Lib CCI]
```

Formula:

```
m_t   = ta.sma(src, len)_t
d_t   = ( Σ_{i=0..len−1} | src_{t−i} − m_t | ) / len            // mean absolute deviation around the current SMA (= ta.dev)
cci_t = ( src_t − m_t ) / ( 0.015·d_t )                           // d = 0 gives na
```

Notes: Lambert (1980). Pine, MT5 (typical price) and TA-Lib use the same formula. The default is `len = 20` following Lambert and Pine (decision 1.16); MT5 and TA-Lib default to 14, and `compat.mql5` passes the value explicitly. The constant 0.015 puts about 70% to 80% of values within ±100. When `d = 0` (flat price) Glot returns `na`; TA-Lib returns 0, and the MT5 handling has not been cross-checked (decision 2.12; see `decisions.md`, group 2).

### ta.cmo

```
fn ta.cmo(src: series<float<U>>, len: simple int = 9) -> series<float>
[stateful] [warmup: len] [na: W] [reference: Pine ta.cmo · MQL5: no built-in (it is part of iVIDyA) · TA-Lib CMO]
```

Formula:

```
chg_t = src_t − src_{t−1}
su = Σ_{i=0..len−1} max(chg_{t−i}, 0);   sd = Σ_{i=0..len−1} max(−chg_{t−i}, 0)
cmo_t = 100·( su − sd ) / ( su + sd )                            // su + sd = 0 gives na
```

Notes: Chande Momentum Oscillator, in [−100, 100]. Uses simple sums like Pine. TA-Lib `CMO` uses Wilder smoothing so it differs from Pine after the first bar; `ta.vidya` uses the simple-sum version (which is correct for MT5 `iVIDyA`).

### ta.tsi

```
fn ta.tsi(src: series<float<U>>, short_len: simple int = 13, long_len: simple int = 25) -> series<float>
[stateful] [warmup: long_len+short_len-1] [na: R] [reference: Pine ta.tsi · MQL5: none · TA-Lib: none]
```

Formula:

```
pc_t = src_t − src_{t−1}
ds(x) = ta.ema( ta.ema(x, long_len), short_len )
tsi_t = 100·ds(pc)_t / ds(|pc|)_t                                  // denominator 0 gives na
```

Notes: True Strength Index (William Blau), in [−100, 100]. Both EMA layers are seeded with an SMA. The signal line (if needed) is `ta.ema(tsi, n)`.

### ta.roc

```
fn ta.roc(src: series<float<U>>, len: simple int) -> series<float>
[stateful] [warmup: len] [na: W] [reference: Pine ta.roc · MQL5: iMomentum − 100 · TA-Lib ROC]
```

Formula: `roc_t = 100·( src_t − src_{t−len} ) / src_{t−len}` (denominator 0 gives `na`).

Notes: A unitless number in percent units. MT5 `iMomentum` equals `100·src_t/src_{t−len}`, that is `ta.roc + 100`.

### ta.mom

```
fn ta.mom(src: series<float<U>>, len: simple int) -> series<float<ΔU>>
[stateful] [warmup: len] [na: W] [reference: Pine ta.mom · MQL5 iMomentum (different formula, see notes) · TA-Lib MOM]
```

Formula: `mom_t = src_t − src_{t−len}`.

Notes: Pine and TA-Lib use a difference; MT5 `iMomentum` is the quotient `100·src_t/src_{t−len}`. Use `ta.roc(src, len) + 100` to get the exact MT5 value; `compat.mql5.iMomentum` does that.

### ta.wpr

```
fn ta.wpr(len: simple int = 14, bars: Bars = chart) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.wpr · MQL5 iWPR · TA-Lib WILLR]
```

Formula:

```
wpr_t = 100·( close_t − highest(high, len)_t ) / ( highest(high, len)_t − lowest(low, len)_t )       // denominator 0 gives na
```

Notes: Williams %R in [−100, 0]. Pine, MT5 and TA-Lib use the same formula; they differ only in handling a zero denominator: Glot returns `na`, TA-Lib returns 0, and MT5 returns 0 (not cross-checked; decision 2.12; see `decisions.md`, group 2).

### ta.ao

```
fn ta.ao(fast: simple int = 5, slow: simple int = 34, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: slow-1] [na: W] [reference: Pine: ta.sma(hl2, 5) − ta.sma(hl2, 34) · MQL5 iAO · TA-Lib: none]
```

Formula: `ao_t = ta.sma(hl2, fast)_t − ta.sma(hl2, slow)_t`, `hl2 = (high + low)/2`.

Notes: Awesome Oscillator (Bill Williams). Returns `dist`. In MT5, the bar is green when `ao_t > ao_{t−1}` and red when smaller; derive this from the series.

### ta.ac

```
fn ta.ac(fast: simple int = 5, slow: simple int = 34, smooth: simple int = 5, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: slow+smooth-2] [na: W] [reference: Pine: ta.ao − ta.sma(ta.ao, 5) · MQL5 iAC · TA-Lib: none]
```

Formula: `ac_t = ao_t − ta.sma(ao, smooth)_t` with `ao = ta.ao(fast, slow)`.

Notes: Accelerator Oscillator (Bill Williams). Returns `dist`.

### ta.bears

```
fn ta.bears(len: simple int = 13, style: simple Style = pine, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: len-1 (pine) · 0 (mt5)] [na: R] [reference: Pine: low − ta.ema(close, 13) · MQL5 iBearsPower · TA-Lib: none]
```

Formula: `bears_t = low_t − ta.ema(close, len, style)_t`.

Notes: Bears Power (Alexander Elder). Returns `dist`; usually negative when sellers are strong.

### ta.bulls

```
fn ta.bulls(len: simple int = 13, style: simple Style = pine, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: len-1 (pine) · 0 (mt5)] [na: R] [reference: Pine: high − ta.ema(close, 13) · MQL5 iBullsPower · TA-Lib: none]
```

Formula: `bulls_t = high_t − ta.ema(close, len, style)_t`.

Notes: Bulls Power (Elder). Returns `dist`.

### ta.demarker

```
fn ta.demarker(len: simple int = 14, bars: Bars = chart) -> series<float>
[stateful] [warmup: len] [na: W] [reference: Pine: none · MQL5 iDeMarker · TA-Lib: none]
```

Formula:

```
demax_t = high_t > high_{t−1} ? high_t − high_{t−1} : 0
demin_t = low_t  < low_{t−1}  ? low_{t−1} − low_t   : 0
dem_t = SMA(demax, len)_t / ( SMA(demax, len)_t + SMA(demin, len)_t )          // denominator 0 gives na
```

Notes: Tom DeMark. The result is in [0, 1], not multiplied by 100 (as in MT5). Commonly used thresholds are 0.3 and 0.7.

### ta.rvi

```
fn ta.rvi(len: simple int = 10, bars: Bars = chart) -> Rvi
[stateful] [warmup: main len+2 · signal len+5] [na: W] [reference: Pine: none · MQL5 iRVI · TA-Lib: none]
```

Formula: `swma6(x)_t = ( x_t + 2·x_{t−1} + 2·x_{t−2} + x_{t−3} ) / 6`.

```
num_t  = swma6(close − open)_t
den_t  = swma6(high − low)_t
main_t   = ( Σ_{i=0..len−1} num_{t−i} ) / ( Σ_{i=0..len−1} den_{t−i} )          // sum over sum; denominator 0 gives na
signal_t = swma6(main)_t
```

Notes: Relative Vigor Index (John Ehlers; the version in MT5). `main` is a unitless number around 0 (usually in [−1, 1]). The field name `signal` matches buffer 1 of `iRVI`.

### ta.trix

```
fn ta.trix(src: series<float<U>>, len: simple int = 14, style: simple Style = pine) -> series<float>
[stateful] [warmup: 3·(len-1)+1 (pine) · 1 (mt5)] [na: R] [reference: Pine: ta.roc(ta.ema(ta.ema(ta.ema(src, len), len), len), 1) · MQL5 iTriX · TA-Lib TRIX]
```

Formula:

```
e3_t   = ta.ema( ta.ema( ta.ema(src, len, style), len, style ), len, style )_t
trix_t = 100·( e3_t − e3_{t−1} ) / e3_{t−1}                       // e3_{t−1} = 0 gives na
```

Notes: Jack Hutson. The percent rate of change of the triple EMA (different from `ta.tema`). TradingView uses a log variant: `10000·change(ema³(log(src)))` (basis points); it is approximately equal to `100·trix` when changes are small, not exactly equal. The factor and denominator of MT5 `iTriX` have not been cross-checked (verify in conformance, decision 2.7; see `decisions.md`, group 2).

### ta.cog

```
fn ta.cog(src: series<float<U>>, len: simple int) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.cog · MQL5: none · TA-Lib: none]
```

Formula (Ehlers):

```
cog_t = − ( Σ_{i=0..len−1} src_{t−i}·(i + 1) ) / ( Σ_{i=0..len−1} src_{t−i} )          // sum 0 gives na
```

Notes: Center of Gravity. The result is the position of the center of gravity in bars, in the range [−len, −1], with no unit. Pine uses the same formula.

---
