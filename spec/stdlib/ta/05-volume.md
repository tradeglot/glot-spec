# Module `ta`: technical indicators: 5. Volume

Part of [ta.md](../ta.md) (index, conventions and contents).

## 5. Volume

Every function in this group reads `volume` of `bars` (by default the tick volume of the bar, or real volume if the data source has it; the choice lives in the `data` layer, and `ta` does not distinguish). If the symbol has no volume, `volume` is `na` and the function returns `na`.
### ta.obv

```
fn ta.obv(style: simple Style = pine, bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.obv · MQL5 iOBV · TA-Lib OBV]
```

Formula:

```
obv_0 = style = pine ? 0 : volume_0
obv_t = obv_{t−1} + sign( close_t − close_{t−1} )·volume_t
```

Notes: On Balance Volume (Joseph Granville). Pine starts from 0 (bar 0 of Pine is `na`, later bars coincide with Glot); MT5 and TA-Lib add the volume of the first bar (an added constant). The difference is a constant, so every comparison by difference or slope is unchanged.

### ta.accdist

```
fn ta.accdist(bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.accdist · MQL5 iAD · TA-Lib AD]
```

Formula:

```
clv_t = high_t = low_t ? 0 : ( (close_t − low_t) − (high_t − close_t) ) / ( high_t − low_t )
ad_t  = ad_{t−1} + clv_t·volume_t              // ad_{−1} = 0
```

Notes: Accumulation/Distribution Line (Marc Chaikin). All three sources use the same formula. `iAD` lets you choose tick or real volume through the input data.

### ta.pvt

```
fn ta.pvt(bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.pvt · MQL5: none · TA-Lib: none]
```

Formula:

```
pvt_0 = 0
pvt_t = pvt_{t−1} + ( close_t − close_{t−1} ) / close_{t−1}·volume_t              // close_{t−1} = 0 adds 0
```

Notes: Price Volume Trend. Like OBV but weighted by the percent price change instead of the sign.

### ta.nvi

```
fn ta.nvi(start: simple float = 1.0, bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.nvi · MQL5: none · TA-Lib: none]
```

Formula (Paul Dysart, Norman Fosback):

```
nvi_0 = start
nvi_t = volume_t < volume_{t−1} ? nvi_{t−1}·( 1 + ( close_t − close_{t−1} ) / close_{t−1} ) : nvi_{t−1}
```

Notes: Negative Volume Index: updated only when volume falls. Pine starts from 1; many sources (StockCharts) start from 1,000: pass `start = 1000` (the Pine start value is to be verified in conformance, decision 2.14; see `decisions.md`, group 2). A unitless index.

### ta.pvi

```
fn ta.pvi(start: simple float = 1.0, bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.pvi · MQL5: none · TA-Lib: none]
```

Formula: like `ta.nvi` but the condition is `volume_t > volume_{t−1}`.

Notes: Positive Volume Index. Same `start` convention as `ta.nvi`.

### ta.wad

```
fn ta.wad(bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.wad · MQL5: none · TA-Lib: none]
```

Formula (Larry Williams):

```
trueHigh_t = max( high_t, close_{t−1} );   trueLow_t = min( low_t, close_{t−1} )          // bar 0: use high_0, low_0
g_t = close_t > close_{t−1} ? close_t − trueLow_t
    : close_t < close_{t−1} ? close_t − trueHigh_t
    : 0
wad_t = wad_{t−1} + g_t                         // wad_{−1} = 0, g_0 = 0
```

Notes: Williams Accumulation/Distribution. Uses no volume; computed from prices, so it returns `dist`.

### ta.iii

```
fn ta.iii(bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.iii · MQL5: none · TA-Lib: none]
```

Formula:

```
t_t   = ( 2·close_t − high_t − low_t ) / ( ( high_t − low_t )·volume_t )               // denominator 0 gives t = 0
iii_t = iii_{t−1} + t_t                         // iii_{−1} = 0
```

Notes: Intraday Intensity Index (David Bostian), in cumulative form like Pine. The quotient `dist / (dist·unitless number)` has no label, so it returns a unitless number. The replacement "denominator 0 gives 0" is a Glot choice so that the series is not poisoned by `na` forever: a bar with zero range or zero volume adds 0 (decision 2.13; see `decisions.md`, group 2).

### ta.wvad

```
fn ta.wvad(bars: Bars = chart) -> series<float>
[stateful] [warmup: 0] [na: W] [reference: Pine ta.wvad · MQL5: none · TA-Lib: none]
```

Formula: `wvad_t = ( close_t − open_t ) / ( high_t − low_t )·volume_t` (`high = low` gives `na`).

Notes: Williams Variable Accumulation/Distribution as in Pine: the per-bar value, not yet accumulated (accumulate with `ta.cum`, or smooth it). Returns a unitless number (a pure price ratio times a unitless volume).

### ta.mfi

```
fn ta.mfi(src: series<float<px>> = hlc3, len: simple int = 14, bars: Bars = chart) -> series<float>
[stateful] [warmup: len] [na: W] [reference: Pine ta.mfi · MQL5 iMFI · TA-Lib MFI]
```

Formula:

```
pos_t = src_t > src_{t−1} ? src_t·volume_t : 0
neg_t = src_t < src_{t−1} ? src_t·volume_t : 0
P = Σ_{i=0..len−1} pos_{t−i};   N = Σ_{i=0..len−1} neg_{t−i}
mfi_t = N = 0 ? ( P > 0 ? 100 : na ) : 100 − 100 / ( 1 + P / N )
```

Notes: Money Flow Index (Gene Quong, Avrum Soudack): a volume-weighted RSI, in [0, 100]. The typical price `hlc3` is the default in all three sources. When `P = N = 0` Glot returns `na`, and with `N = 0` and `P > 0` it returns 100; TA-Lib returns 0 on a zero denominator (decision 2.12; see `decisions.md`, group 2).

### ta.cmf

```
fn ta.cmf(len: simple int = 20, bars: Bars = chart) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine: none (build it yourself) · MQL5: none · TA-Lib: none]
```

Formula (Marc Chaikin):

```
clv_t = high_t = low_t ? 0 : ( (close_t − low_t) − (high_t − close_t) ) / ( high_t − low_t )
cmf_t = ( Σ_{i=0..len−1} clv_{t−i}·volume_{t−i} ) / ( Σ_{i=0..len−1} volume_{t−i} )          // volume sum 0 gives na
```

Notes: Chaikin Money Flow, in [−1, 1].

### ta.chaikin

```
fn ta.chaikin(fast: simple int = 3, slow: simple int = 10, method: simple MaMethod = ema, style: simple Style = pine, bars: Bars = chart) -> series<float>
[stateful] [warmup: slow-1] [na: R] [reference: Pine: ta.ema(ta.accdist, 3) − ta.ema(ta.accdist, 10) · MQL5 iChaikin · TA-Lib ADOSC]
```

Formula: `chaikin_t = ta.ma(ta.accdist, fast, method, style)_t − ta.ma(ta.accdist, slow, method, style)_t`.

Notes: Chaikin Oscillator. Because it is the difference of two averages of the same accumulation, the starting constant of `accdist` cancels out. The defaults `3`, `10`, EMA match `iChaikin` and `ADOSC`.

### ta.force

```
fn ta.force(len: simple int = 13, method: simple MaMethod = sma, style: simple Style = pine, bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: len (pine) · 1 (mt5, method = ema)] [na: W (sma, lwma) · R (ema, smma)] [reference: Pine: none (build it yourself) · MQL5 iForce · TA-Lib: none]
```

Formula:

```
m_t = ta.ma(close, len, method, style)_t
force_t = volume_t·( m_t − m_{t−1} )
```

Notes: Force Index (Alexander Elder) as defined by MT5 `iForce`: volume times the change of the price average. Elder's original uses an EMA 13 of `(close − close[1])·volume`, equivalent to `ta.ema(ta.change(close)·volume, 13)`. Both variants are valid; Glot follows MT5 so that converted code matches. Returns `dist` (a `dist` product times a unitless volume).

### ta.bwmfi

```
fn ta.bwmfi(bars: Bars = chart) -> series<float<dist>>
[stateful] [warmup: 0] [na: W] [reference: Pine: none (build it yourself) · MQL5 iBWMFI · TA-Lib: none]
```

Formula: `bwmfi_t = ( high_t − low_t ) / volume_t` (volume 0 gives `na`).

Notes: Market Facilitation Index (Bill Williams): how far price moves per unit of volume. MT5 colors the bar by the pair (MFI, volume) rising or falling against the previous bar (green, brown, pink, blue); derive it with `bwmfi_t > bwmfi_{t−1}` and `volume_t > volume_{t−1}`. Returns `dist` (`dist` divided by a unitless volume).

### ta.volumes

```
fn ta.volumes(bars: Bars = chart) -> Volumes
[stateful] [warmup: 1 (rising)] [na: W] [reference: Pine: volume · MQL5 iVolumes · TA-Lib: none]
```

```glot
struct Volumes {
    value:  series<float>
    rising: series<bool>        // volume > volume[1]
}
```

Formula: `value_t = volume_t`; `rising_t = volume_t > volume_{t−1}`.

Notes: MT5 `iVolumes` is the volume bar, painted green when larger than the previous bar. The choice between tick and real volume (`applied_volume`) lives in the data source of `bars`.

### ta.vwap

```
fn ta.vwap(src: series<float<px>> = hlc3, anchor: series<bool> = time.change(D1, symbol_info().tz), mult: simple float = 1.0, bars: Bars = chart) -> Bands<px>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.vwap (with anchor and stdev_mult) · MQL5: no built-in · TA-Lib: none]
```

Formula: at a bar with `anchor = true` (and the first bar) reset the three sums to 0; then on each bar, including the one just reset:

```
sv  += src_t·volume_t
sv2 += src_t·src_t·volume_t
sw  += volume_t
basis_t = sw = 0 ? na : sv / sw                                  // the VWAP line
var_t   = max( sv2 / sw − basis_t², 0 )
sd_t    = sqrt(var_t)                                            // volume-weighted standard deviation
upper_t = basis_t + mult·sd_t
lower_t = basis_t − mult·sd_t
```

Notes: Volume Weighted Average Price. `anchor` decides when to reset: use `time.change(D1, tz)`, `time.change(W1, tz)`, ... (`core.md` §5.6), `session.is_first_bar(s)` for a session anchor (`data-and-trading.md`), or a self-defined `bool` series (for example the start of each Asian session). `mult = 0` gives `upper = lower = basis`. `ta.vwap(src, anchor).basis` is the plain Pine VWAP when bands are not needed. The bands use the volume standard deviation, like Pine's `stdev_mult`. Resetting at the `anchor` bar is not look-ahead because `anchor` depends only on `time`. (There is no `ta.new_period`; decision 1.9.)


---
