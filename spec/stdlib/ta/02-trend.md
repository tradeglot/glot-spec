# Module `ta`: technical indicators: 2. Trend

Part of [ta.md](../ta.md) (index, conventions and contents).

## 2. Trend

### ta.supertrend

```
fn ta.supertrend(factor: simple float = 3.0, atr_len: simple int = 10, bars: Bars = chart) -> Supertrend
[stateful] [warmup: atr_len-1] [na: W] [reference: Pine ta.supertrend · MQL5: no built-in · TA-Lib: none]
```

Formula: `mid = hl2`, `atr = ta.atr(atr_len)` (Pine style, that is RMA of TR). At each bar that has `atr`:

```
upper_raw = mid + factor·atr
lower_raw = mid − factor·atr
lower_t = (lower_raw > lower_{t−1} or close_{t−1} < lower_{t−1}) ? lower_raw : lower_{t−1}
upper_t = (upper_raw < upper_{t−1} or close_{t−1} > upper_{t−1}) ? upper_raw : upper_{t−1}
dir_t:
   first valid bar:                       dir = −1,  lower = lower_raw, upper = upper_raw
   dir_{t−1} = −1 (downtrend):  dir = close_t > upper_t ? +1 : −1
   dir_{t−1} = +1 (uptrend):    dir = close_t < lower_t ? −1 : +1
line_t = dir_t = +1 ? lower_t : upper_t
```

Notes: `dir = +1` is an uptrend (the line is below price), `dir = −1` is a downtrend. Pine uses the opposite sign (`−1` up, `+1` down); `compat.pine` flips the sign. Glot chooses `+1` for up to match the color rule (up is blue) and so that `dir` reads naturally. ATR uses `ta.atr` with its default `style = pine`. `line` carries label `px`.

### ta.sar

```
fn ta.sar(start: simple float = 0.02, inc: simple float = 0.02, max: simple float = 0.2, bars: Bars = chart) -> series<float<px>>
[stateful] [warmup: 1] [na: W] [reference: Pine ta.sar · MQL5 iSAR(step, maximum) · TA-Lib SAR]
```

Formula: Parabolic SAR (Welles Wilder). State: `up` (SAR below price, uptrend), `ep` (extreme point), `af` (acceleration factor), `sar`.

```
bar 1 (the second bar):
    if close_1 > close_0: up = true,  ep = high_1, sar = low_0
    otherwise:            up = false, ep = low_1,  sar = high_0
    af = start;  firstTrendBar = true
each bar t ≥ 1:
    sar = sar + af·(ep − sar)
    if up and sar > low_t:        // reversal down
        up = false;  sar = max(high_t, ep);  ep = low_t;  af = start;  firstTrendBar = true
    if not up and sar < high_t:   // reversal up
        up = true;   sar = min(low_t, ep);   ep = high_t; af = start;  firstTrendBar = true
    if not firstTrendBar:
        if up and high_t > ep:        ep = high_t;  af = min(af + inc, max)
        if not up and low_t < ep:     ep = low_t;   af = min(af + inc, max)
    clamp by the two previous bars:
        if up:     sar = min(sar, low_{t−1});  and if t > 1: sar = min(sar, low_{t−2})
        if not up: sar = max(sar, high_{t−1}); and if t > 1: sar = max(sar, high_{t−2})
sar_t is the result
```

(`firstTrendBar` is reset to `false` at the start of each bar, except bar 1.)

Notes: The formula above follows the Pine implementation. MT5 `iSAR` is also Wilder's SAR with `step = start = inc`, but it picks the initial trend and handles the first bars differently, so the two lines can differ until the first reversal and then coincide. The MT5 default parameters are `step = 0.02`, `maximum = 0.2`. Trend direction: `sar < close` is up (verify in conformance, decision 2.6; see `decisions.md`, group 2). TA-Lib `SAR` picks the first trend from the directional movement of bar 1 (+DM against −DM), while Glot uses `close_1 > close_0`; the two can start in opposite directions and then coincide after the first reversal.

### ta.dmi

```
fn ta.dmi(di_len: simple int = 14, adx_len: simple int = 14, style: simple Style = pine, bars: Bars = chart) -> Dmi
[stateful] [warmup: di_len (plus, minus) · di_len+adx_len-1 (adx)] [na: W] [reference: Pine ta.dmi · MQL5 iADXWilder (style = pine), iADX (style = mt5) · TA-Lib PLUS_DI, MINUS_DI, ADX]
```

Formula (`style = pine`, Wilder):

```
up_t   = high_t − high_{t−1}
down_t = low_{t−1} − low_t
plusDM_t  = (up > down and up > 0)   ? up   : 0
minusDM_t = (down > up and down > 0) ? down : 0
tr_t   = ta.tr(handle_na = false)                                   // bar 0 is na
trN    = ta.rma(tr, di_len)
plus_t  = 100·ta.rma(plusDM, di_len)_t  / trN_t
minus_t = 100·ta.rma(minusDM, di_len)_t / trN_t                     // if trN = 0: keep the previous value (fixnan)
sum_t  = plus_t + minus_t
dx_t   = |plus_t − minus_t| / (sum_t = 0 ? 1 : sum_t)
adx_t  = 100·ta.rma(dx, adx_len)_t
```

`style = mt5`: every `ta.rma` above is replaced by `ta.ema(·, n, style = mt5)` (factor `2/(n+1)`); the rest stays the same.

Notes: This is the largest difference between platforms. MT5 `iADX` smooths `+DM`, `−DM`, `TR` and DX with an EMA, so MT5's ADX reacts faster than Wilder's and the two series differ clearly, not only in warm-up. `iADXWilder` (MT5), Pine `ta.dmi` and TA-Lib use Wilder smoothing (`α = 1/n`); the differences among them are only in the seed. TA-Lib seeds its running sums with the first `len − 1` values and then applies one Wilder step, Pine seeds with an SMA, so +DI and −DI differ on the early bars and converge. The author has not checked the exact formula of `iADX` line by line against the MT5 source (verify in conformance, decision 2.1; see `decisions.md`, group 2). `di_len` and `adx_len` default to 14.

### ta.adx

```
fn ta.adx(di_len: simple int = 14, adx_len: simple int = 14, style: simple Style = pine, bars: Bars = chart) -> series<float>
[stateful] [warmup: di_len+adx_len-1] [na: W] [reference: Pine ta.dmi (third component) · MQL5 iADXWilder / iADX · TA-Lib ADX]
```

Formula: `ta.dmi(di_len, adx_len, style, bars).adx`.

Notes: Convenient when only ADX is needed. Pine v6 has no separate `ta.adx`, only `ta.dmi`. `style = pine` is equivalent to `iADXWilder`, `style = mt5` is equivalent to `iADX`.

### ta.aroon

```
fn ta.aroon(len: simple int = 25, bars: Bars = chart) -> Aroon
[stateful] [warmup: len] [na: W] [reference: Pine: none (built from ta.highestbars) · MQL5: no built-in · TA-Lib AROON]
```

Formula (Tushar Chande), a window of `len + 1` bars including the current bar:

```
up_t   = 100·( len − ta.highestbars(high, len + 1)_t ) / len        // highestbars = number of bars since the high, 0..len
down_t = 100·( len − ta.lowestbars(low, len + 1)_t ) / len
```

Notes: A high at the current bar gives `up = 100`; a high `len` bars ago gives `0`. When several highs are equal, the most recent is used (the rule of `ta.highestbars`). The Aroon oscillator = `up − down`. The window of `len + 1` follows Chande and TA-Lib.

### ta.ichimoku

```
fn ta.ichimoku(tenkan_len: simple int = 9, kijun_len: simple int = 26, senkou_b_len: simple int = 52, displacement: simple int = 26, style: simple Style = pine, bars: Bars = chart) -> Ichimoku
[stateful] [warmup: see table] [na: W] [reference: Pine: ichimoku formula in the sample library (donchian) · MQL5 iIchimoku · TA-Lib: none]
```

```glot
struct Ichimoku {
    tenkan:   series<float<px>>   // Tenkan-sen: conversion line
    kijun:    series<float<px>>   // Kijun-sen: base line
    senkou_a: series<float<px>>   // Senkou Span A unshifted: the value computed at this bar, to be drawn forward
    senkou_b: series<float<px>>   // Senkou Span B unshifted
    cloud_a:  series<float<px>>   // Span A shifted: the cloud value located exactly at this bar (computed from s bars ago)
    cloud_b:  series<float<px>>   // Span B shifted
    chikou:   series<float<px>>   // Chikou Span unshifted: equals close, to be drawn back s bars
}
```

Formula: `donchian(n)_t = ( ta.highest(high, n)_t + ta.lowest(low, n)_t ) / 2`.

```
s = style = pine ? displacement − 1 : displacement          // number of bars shifted
tenkan_t   = donchian(tenkan_len)_t
kijun_t    = donchian(kijun_len)_t
senkou_a_t = ( tenkan_t + kijun_t ) / 2
senkou_b_t = donchian(senkou_b_len)_t
chikou_t   = close_t
cloud_a_t  = senkou_a_{t−s}
cloud_b_t  = senkou_b_{t−s}
```

| Field | Warm-up (number of leading `na` bars) |
| --- | --- |
| `tenkan` | `tenkan_len − 1` |
| `kijun` | `kijun_len − 1` |
| `senkou_a` | `max(tenkan_len, kijun_len) − 1` |
| `senkou_b` | `senkou_b_len − 1` |
| `cloud_a` | `max(tenkan_len, kijun_len) − 1 + s` |
| `cloud_b` | `senkou_b_len − 1 + s` |
| `chikou` | 0 |

Note on look-ahead: shifting Senkou forward is valid because the cloud at bar `t` only uses data up to bar `t − s`; those are `cloud_a`, `cloud_b`. Chikou is the opposite: the lagging line is drawn back `s` bars, so the value `close_t` belongs to bar `t − s`. In `strategy`, comparing Chikou with price must be written `close > close[s]` (current price against the price `s` bars ago), not drawn backward. `plot(senkou_a, offset = s)` and `plot(chikou, offset = −s)` are for `indicator`.

Note on Pine and MT5: TradingView draws the cloud shifted `displacement − 1 = 25` bars (counting the current bar), while MT5 shifts exactly `Kijun = 26` bars. Glot follows `style`; the default is `pine`. Uncertain point: the number of bars MT5 shifts (verify in conformance, decision 2.5; see `decisions.md`, group 2).

### ta.alligator

```
fn ta.alligator(src: series<float<px>> = hl2, jaw_len: simple int = 13, jaw_shift: simple int = 8, teeth_len: simple int = 8, teeth_shift: simple int = 5, lips_len: simple int = 5, lips_shift: simple int = 3) -> Alligator
[stateful] [warmup: len-1+shift of each line] [na: R] [reference: Pine: none · MQL5 iAlligator (MODE_SMMA, PRICE_MEDIAN) · TA-Lib: none]
```

```glot
struct Alligator {
    jaw:   series<float<px>>    // Jaw line (blue)
    teeth: series<float<px>>    // Teeth line (red)
    lips:  series<float<px>>    // Lips line (green)
}
```

Formula (Bill Williams):

```
jaw_t   = ta.rma(src, jaw_len)_{t − jaw_shift}
teeth_t = ta.rma(src, teeth_len)_{t − teeth_shift}
lips_t  = ta.rma(src, lips_len)_{t − lips_shift}
```

Notes: The three lines are the SMMA (`ta.rma`) of the median price, shifted forward. The value at bar `t` is the value of the line drawn exactly at bar `t`, computed from older bars, so there is no look-ahead. This value matches MT5 `CopyBuffer(iAlligator, buffer, shift = 0)`. For the unshifted line, set `shift = 0`. Warm-up: `jaw` `jaw_len − 1 + jaw_shift` bars, the other lines similarly.

### ta.gator

```
fn ta.gator(src: series<float<px>> = hl2, jaw_len: simple int = 13, jaw_shift: simple int = 8, teeth_len: simple int = 8, teeth_shift: simple int = 5, lips_len: simple int = 5, lips_shift: simple int = 3) -> Gator
[stateful] [warmup: equal to the longest warm-up of the two lines used] [na: R] [reference: Pine: none · MQL5 iGator · TA-Lib: none]
```

```glot
struct Gator {
    upper:      series<float<dist>>   // upper bar, ≥ 0
    lower:      series<float<dist>>   // lower bar, ≤ 0
    upper_grow: series<bool>          // |upper| larger than the previous bar (green bar)
    lower_grow: series<bool>          // |lower| larger than the previous bar (green bar)
}
```

Formula: with `a = ta.alligator(...)`:

```
upper_t = | a.jaw_t − a.teeth_t |
lower_t = − | a.teeth_t − a.lips_t |
upper_grow_t = upper_t > upper_{t−1}
lower_grow_t = |lower_t| > |lower_{t−1}|
```

Notes: The Gator Oscillator (Bill Williams) measures how far the three Alligator lines open and close. The MT5 color rule (green when the bar is larger than the previous bar, red when smaller) is represented by two `bool` fields. The detail of the MT5 color rule for the lower bar has not been checked against the source (verify in conformance, decision 2.20; see `decisions.md`, group 2).

---
