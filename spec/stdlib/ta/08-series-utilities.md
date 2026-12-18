# Module `ta`: technical indicators: 8. Series utilities

Part of [ta.md](../ta.md) (index, conventions and contents).

## 8. Series utilities

### ta.change

```
fn ta.change(src: series<float<U>>, len: simple int = 1) -> series<float<ΔU>>
[stateful] [warmup: len] [na: W] [reference: Pine ta.change · MQL5: none (subtract yourself) · TA-Lib: MOM]
```

Formula: `change_t = src_t − src_{t−len}`.

Notes: `ta.change(close)` returns `dist`. The formula is the same as `ta.mom`; the name `change` is used for short-term differences in code, `mom` when you want the indicator name.

### ta.cum

```
fn ta.cum(src: series<float<U>>) -> series<float<U>>
[stateful] [warmup: 0] [na: C] [reference: Pine ta.cum · MQL5: none · TA-Lib: none]
```

Formula: `cum_t = cum_{t−1} + src_t`, `cum_{−1} = 0`. If `src` is `na`: skip it, `cum_t = cum_{t−1}`.

Notes: A running total from the start of history. `U` must not be `px`. The result depends on the starting point of the loaded data; for a per-session total use `ta.vwap` or reset with `var`.

### ta.cross

```
fn ta.cross(a: series<float<U>>, b: series<float<U>>) -> series<bool>
[stateful] [warmup: 1] [na: W] [reference: Pine ta.cross · MQL5: none · TA-Lib: none]
```

Formula: `cross_t = crossover_t or crossunder_t`.

Notes: Equivalent to the language operator `a crosses b` (spec §6). If the Pine implementation of `ta.cross` relies on the sign of `a − b`, it may report `true` when `a` touches `b` from below without passing it (`a[1] < b[1]` and `a = b`); Glot does not report that case because no real cross has happened. The Pine implementation has not been verified (verify in conformance, decision 2.9; see `decisions.md`, group 2).

### ta.crossover

```
fn ta.crossover(a: series<float<U>>, b: series<float<U>>) -> series<bool>
[stateful] [warmup: 1] [na: W] [reference: Pine ta.crossover · MQL5: none · TA-Lib: none]
```

Formula: `crossover_t = a_t > b_t and a_{t−1} ≤ b_{t−1}`.

Notes: This is exactly `a crosses_over b`. Touching and then passing (`a[1] = b[1]`, `a > b`) counts as a cross up. A comparison with `na` gives `false`. The two arguments must have the same unit label (`GLT-E0802`); constants are accepted and lifted to a series (for example `ta.crossover(rsi, 30)` with `rsi` a unitless number).

### ta.crossunder

```
fn ta.crossunder(a: series<float<U>>, b: series<float<U>>) -> series<bool>
[stateful] [warmup: 1] [na: W] [reference: Pine ta.crossunder · MQL5: none · TA-Lib: none]
```

Formula: `crossunder_t = a_t < b_t and a_{t−1} ≥ b_{t−1}`.

Notes: This is exactly `a crosses_under b`.

### ta.rising

```
fn ta.rising(src: series<float<U>>, len: simple int) -> series<bool>
[stateful] [warmup: len] [na: W] [reference: Pine ta.rising · MQL5: none · TA-Lib: none]
```

Formula: `rising_t = AND_{j=0..len−1} ( src_{t−j} > src_{t−j−1} )`, that is, rising for `len` consecutive bars.

Notes: The Glot definition is **strictly rising on each consecutive bar**. The Pine description ("greater than every previous value within `len` bars") can be read as `src_t > ta.highest(src[1], len)`, which is different; the author has not verified the Pine implementation (verify in conformance, decision 2.9; see `decisions.md`, group 2). If you need the other meaning, write `src > ta.highest(src[1], len)` directly.

### ta.falling

```
fn ta.falling(src: series<float<U>>, len: simple int) -> series<bool>
[stateful] [warmup: len] [na: W] [reference: Pine ta.falling · MQL5: none · TA-Lib: none]
```

Formula: `falling_t = AND_{j=0..len−1} ( src_{t−j} < src_{t−j−1} )`.

Notes: Symmetric to `ta.rising`.

### ta.highest

```
fn ta.highest(src: series<float<U>>, len: simple int) -> series<float<U>>
fn ta.highest(len: simple int, bars: Bars = chart) -> series<float<px>>                  // src = high
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.highest · MQL5 iHighest + iHigh · TA-Lib MAX]
```

Formula: `highest_t = max( src_{t−len+1}, ..., src_t )`.

Notes: The window includes the current bar. An `na` in the window gives `na` (rule `[na: W]`; Pine skips `na`; verify in conformance, decision 2.11; see `decisions.md`, group 2). MQL5 `iHighest` returns a bar index, which corresponds to `ta.highestbars`.

### ta.lowest

```
fn ta.lowest(src: series<float<U>>, len: simple int) -> series<float<U>>
fn ta.lowest(len: simple int, bars: Bars = chart) -> series<float<px>>                   // src = low
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.lowest · MQL5 iLowest + iLow · TA-Lib MIN]
```

Formula: `lowest_t = min( src_{t−len+1}, ..., src_t )`.

Notes: Symmetric to `ta.highest`.

### ta.highestbars

```
fn ta.highestbars(src: series<float<U>>, len: simple int) -> series<int>
fn ta.highestbars(len: simple int, bars: Bars = chart) -> series<int>                    // src = high
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.highestbars (opposite sign) · MQL5 iHighest · TA-Lib MAXINDEX]
```

Formula: `highestbars_t = k` with `k` in `0..len−1` is the number of bars from the current bar back to the bar with the largest `src` in the window of `len` bars (`k = 0`: the current bar). If several bars share the largest value, take the bar **closest to the current one** (smallest `k`).

Notes: Glot returns a non-negative number, used directly as an index: `high[ta.highestbars(high, 20)]` equals `ta.highest(high, 20)`. Pine returns a non-positive number (`−k`); `compat.pine` flips the sign. The tie rule matches TA-Lib `MAXINDEX` / `MININDEX` (decision 2.10; see `decisions.md`, group 2); how Pine picks the bar on ties is still to be checked.

### ta.lowestbars

```
fn ta.lowestbars(src: series<float<U>>, len: simple int) -> series<int>
fn ta.lowestbars(len: simple int, bars: Bars = chart) -> series<int>                     // src = low
[stateful] [warmup: len-1] [na: W] [reference: Pine ta.lowestbars (opposite sign) · MQL5 iLowest · TA-Lib MININDEX]
```

Formula: like `ta.highestbars` but looking for the smallest value; on ties take the bar closest to the current one.

### ta.barssince

```
fn ta.barssince(cond: series<bool>) -> series<int>?
[stateful] [warmup: 0 (na until the first true)] [na: a na condition counts as false] [reference: Pine ta.barssince · MQL5: none · TA-Lib: none]
```

Formula:

```
barssince_t = cond_t ? 0 : ( barssince_{t−1} is na ? na : barssince_{t−1} + 1 )
```

Notes: Returns `na` until the first time `cond` is true. `0` at the bar where the condition is true. Use `ta.barssince(x) ?? 9999` to get an integer. Calling it inside a branch is error `GLT-E0201`, like every stateful function.

### ta.valuewhen

```
fn ta.valuewhen<T>(cond: series<bool>, src: series<T>, occurrence: simple int = 0) -> series<T>
[stateful] [warmup: 0 (na until the occurrence+1-th true)] [na: a na condition counts as false] [reference: Pine ta.valuewhen · MQL5: none · TA-Lib: none]
```

Formula: let `t_0 > t_1 > ...` be the bars where `cond` is true, counted from the current bar backward (including the current bar).

```
valuewhen_t = src_{ t_occurrence }          // occurrence = 0: the most recent; 1: the one before that; ...
```

Notes: `na` if `cond` has not yet been true `occurrence + 1` times. `occurrence ≥ 0` and is a `simple int`. The value is taken at the bar where `cond` is true (not the current bar), so there is no look-ahead. `T` is any value type (number, `bool`, `time`, ...).

### ta.max_all

```
fn ta.max_all(src: series<float<U>>) -> series<float<U>>
[stateful] [warmup: 0] [na: R] [reference: Pine ta.max · MQL5: none · TA-Lib: none]
```

Formula: `max_all_t = max( src_0, ..., src_t )`, skipping `na`.

Notes: The maximum since the start of history. Depends on the starting point of the loaded data. Renamed from Pine's `ta.max` so it is not confused with `math.max` (two numbers).

### ta.min_all

```
fn ta.min_all(src: series<float<U>>) -> series<float<U>>
[stateful] [warmup: 0] [na: R] [reference: Pine ta.min · MQL5: none · TA-Lib: none]
```

Formula: `min_all_t = min( src_0, ..., src_t )`, skipping `na`.

### ta.fixnan

```
fn ta.fixnan(src: series<float<U>>) -> series<float<U>>
[stateful] [warmup: 0 (na until the first valid value)] [na: R] [reference: Pine fixnan · MQL5: none · TA-Lib: none]
```

Formula: `fixnan_t = src_t is na ? fixnan_{t−1} : src_t`.

Notes: Replaces `na` with the nearest previous valid value (unlike `x ?? 0`, which replaces with a constant). The series stays `na` at the start until the first valid value. A stateful function.

There is no `ta.new_period` (decision 1.9). For calendar and session periods use `time.change(tf, tz)` (`core.md` §5.6) and `session.is_first_bar(s)` (`data-and-trading.md`); they are the anchors for `ta.vwap` and `ta.pivots`.


---
