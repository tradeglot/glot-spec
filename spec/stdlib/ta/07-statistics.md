# Module `ta`: technical indicators: 7. Statistics

Part of [ta.md](../ta.md) (index, conventions and contents).

## 7. Statistics

### ta.stdev

```
fn ta.stdev(src: series<float<U>>, len: simple int, biased: simple bool = true) -> series<float<ΔU>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.stdev · MQL5 iStdDev(MODE_SMA) · TA-Lib STDDEV (nbdev = 1)]
```

Formula (two passes, summed oldest to newest):

```
m_t = ( Σ_{i=0..len−1} src_{t−i} ) / len
stdev_t = sqrt( ( Σ_{i=0..len−1} ( src_{t−i} − m_t )² ) / ( biased ? len : len − 1 ) )
```

Notes: `biased = true` (population, denominator `len`) is the default and is what Pine, MT5 and TA-Lib use; it is also what `ta.bb` uses. `biased = false` (sample, denominator `len − 1`) needs `len ≥ 2`. Pine computes with the one-pass formula `Σx²/len − m²`; Glot uses two passes for numerical stability, and the difference is within a 1e-9 tolerance. `px` in, `dist` out.

### ta.variance

```
fn ta.variance(src: series<float<U>>, len: simple int, biased: simple bool = true) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.variance · MQL5: none · TA-Lib VAR]
```

Formula: `variance_t = stdev_t²`, computed directly as `( Σ ( src_{t−i} − m_t )² ) / ( biased ? len : len − 1 )`.

Notes: Returns a unitless number carrying a squared unit (`dist²`), with no label.

### ta.dev

```
fn ta.dev(src: series<float<U>>, len: simple int) -> series<float<ΔU>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.dev · MQL5: none · TA-Lib: none]
```

Formula: `dev_t = ( Σ_{i=0..len−1} | src_{t−i} − m_t | ) / len` with `m_t = ta.sma(src, len)_t`.

Notes: Mean absolute deviation around the current SMA. It is the denominator in `ta.cci`.

### ta.correlation

```
fn ta.correlation(src1: series<float<U>>, src2: series<float<V>>, len: simple int) -> series<float>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.correlation · MQL5: none · TA-Lib CORREL]
```

Formula (Pearson):

```
m1 = ( Σ src1 ) / len;  m2 = ( Σ src2 ) / len
corr_t = ( Σ_i ( src1_{t−i} − m1 )·( src2_{t−i} − m2 ) ) / sqrt( ( Σ_i ( src1_{t−i} − m1 )² )·( Σ_i ( src2_{t−i} − m2 )² ) )          // denominator 0 gives na
```

Notes: In [−1, 1]. The two series may have different units. `len ≥ 2`. The result is clamped to [−1, 1] to remove rounding error.

### ta.median

```
fn ta.median(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.median · MQL5: none · TA-Lib: none]
```

Formula: sort the `len` values in the window ascending `x_(1) ≤ ... ≤ x_(len)`. Odd `len`: `x_((len+1)/2)`. Even `len`: `( x_(len/2) + x_(len/2+1) ) / 2`.

Notes: Same result on every platform. Sorting uses ordinary numeric order, independent of the implementation.

### ta.mode

```
fn ta.mode(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.mode · MQL5: none · TA-Lib: none]
```

Formula: the value that appears most often in the window of `len` bars, compared for equality bit by bit as `float`. If several values have the same count, take the **smallest** of them.

Notes: Useful for discrete data (prices rounded to the tick size). For continuous prices each value usually appears only once and the result is the smallest value in the window.

### ta.percentile_linear_interpolation

```
fn ta.percentile_linear_interpolation(src: series<float<U>>, len: simple int, percentage: simple float) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.percentile_linear_interpolation · MQL5: none · TA-Lib: none (Excel PERCENTILE.INC, NumPy "linear")]
```

Formula: sort the window ascending, indexed from 0: `x_[0] ≤ ... ≤ x_[len−1]`. With `percentage = p` in [0, 100]:

```
pos  = p / 100·( len − 1 )
lo   = floor(pos);   frac = pos − lo
value = x_[lo] + frac·( x_[min(lo+1, len−1)] − x_[lo] )
```

Notes: Example `x = [15, 20, 35, 40, 50]`, `p = 40`: `pos = 1.6`, `value = 20 + 0.6·15 = 29`. The "linear interpolation between the two nearest ranks" method has several variants in statistics; Glot picks the variant that includes both ends (like `PERCENTILE.INC` and the NumPy default). Pine claims linear interpolation but the exact variant has not been verified by the author (verify in conformance, decision 2.16; see `decisions.md`, group 2). `p` outside [0, 100] is error `GLT-E0211`.

### ta.percentile_nearest_rank

```
fn ta.percentile_nearest_rank(src: series<float<U>>, len: simple int, percentage: simple float) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.percentile_nearest_rank · MQL5: none · TA-Lib: none]
```

Formula: sort the window ascending, indexed from 1: `x_(1) ≤ ... ≤ x_(len)`:

```
rank  = max( 1, ceil( p / 100·len ) )
value = x_(rank)
```

Notes: Example `x = [15, 20, 35, 40, 50]`, `p = 40`: `rank = ceil(2.0) = 2`, `value = 20`. Always returns a value that exists in the window. The window includes the current bar.

### ta.percentrank

```
fn ta.percentrank(src: series<float<U>>, len: simple int) -> series<float>
[stateful] [warmup: len] [na: W] [reference: Pine ta.percentrank · MQL5: none · TA-Lib: none]
```

Formula:

```
percentrank_t = 100·( number of i in 1..len satisfying src_{t−i} ≤ src_t ) / len
```

Notes: The percentage of the `len` **previous** bars (not counting the current bar) whose value is less than or equal to the current value; in [0, 100]. Warm-up of `len` bars. This function measures the position of the current value in history, unlike the `percentile_*` functions (which measure the value at a rank). (Window and comparison to be verified in conformance, decision 2.17; see `decisions.md`, group 2.)

### ta.range

```
fn ta.range(src: series<float<U>>, len: simple int) -> series<float<ΔU>>
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.range · MQL5: none · TA-Lib: none (MAX − MIN)]
```

Formula: `range_t = ta.highest(src, len)_t − ta.lowest(src, len)_t`.

Notes: The range within the window. `px` in, `dist` out.

### ta.sum

```
fn ta.sum(src: series<float<U>>, len: simple int) -> series<float<U>>
[stateful] [warmup: len-1] [na: W] [reference: Pine math.sum · MQL5: none · TA-Lib SUM]
```

Formula: `sum_t = Σ_{i=0..len−1} src_{t−i}`, summed oldest to newest.

Notes: `U` must not be `px` (adding a price to a price is error `GLT-E0801`, spec §4.4); use it for `dist`, `qty`, unitless numbers. Pine puts this function in `math`; Glot puts it in `ta` because it is a stateful window function, and `compat.pine` maps `math.sum` here.

---
