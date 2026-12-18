# Glot 0.3 standard library: machine learning, testing, replay, logging, backtest: 2. `ml.features`: built-in normalized features

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 2. `ml.features`: built-in normalized features

Every function returns a `series<float>` unitless number (no unit label), so it can be passed straight to `predict`. Formulas are fixed so the Python SDK and Glot produce the same numbers.

Notation: `x[k]` is the value `k` bars ago; `ln` is the natural logarithm; `stdev_pop` is the population standard deviation (divide by `n`), matching Pine's `ta.stdev`. Functions that use historical indexing are **stateful functions** (spec §7.1): do not call them inside a branch or loop (`GLT-E0201`).

### 2.1 `returns`

```
fn ml.features.returns(src: series<float<px>> = close, n: simple int = 1) -> series<float>
   [stateful] [warmup: n]
```

Formula: `returns = src / src[n] - 1`. `na` if `src[n]` is `na` or zero. `[reference: Pine ta.roc(src, n) / 100]`.

### 2.2 `log_returns`

```
fn ml.features.log_returns(src: series<float<px>> = close, n: simple int = 1) -> series<float>
   [stateful] [warmup: n]
```

Formula: `log_returns = ln(src / src[n])`. `na` if either value is `<= 0`.

### 2.3 `zscore`

```
fn ml.features.zscore(src: series<float>, len: simple int) -> series<float>
   [stateful] [warmup: len] [len >= 2]
```

Formula: `zscore = (src - ta.sma(src, len)) / stdev_pop(src, len)`. If `stdev_pop = 0`, returns `0.0` (not `na`, so the model does not stall in a flat-price region). The window contains the current bar and the previous `len - 1` bars.

### 2.4 `rank`

```
fn ml.features.rank(src: series<float>, len: simple int) -> series<float>
   [stateful] [warmup: len]
```

Percentile rank of the current value against the previous `len` values:

```
rank = ( #{ j in 1..=len : src[j] <  src[0] } + 0.5 * #{ j in 1..=len : src[j] == src[0] } ) / len
```

The result is in `[0, 1]`. Unlike Pine's `ta.percentrank` (which returns 0..100 and does not halve ties), so there is no direct `[reference]` cross-check (verify in conformance, decision 2.22).

### 2.5 `volatility`

```
fn ml.features.volatility(len: simple int = 20) -> series<float>
   [stateful] [warmup: len] [len >= 2]
```

Formula: `volatility = stdev_pop(log_returns(close, 1), len)`. This is per-bar volatility, not annualized.

### 2.6 `rsi_norm`, `atr_norm`

```
fn ml.features.rsi_norm(len: simple int = 14) -> series<float>
   [stateful] [warmup: len]
fn ml.features.atr_norm(len: simple int = 14) -> series<float>
   [stateful] [warmup: len]
```

| Function | Formula |
| --- | --- |
| `rsi_norm` | `ta.rsi(close, len) / 100`, in `[0, 1]` |
| `atr_norm` | `ta.atr(len) / close` (`dist / px` gives a unitless number) |

### 2.7 `ema_slope`

```
fn ml.features.ema_slope(src: series<float<px>> = close, len: simple int = 20, k: simple int = 1) -> series<float>
   [stateful] [warmup: len + k]
```

Formula: `ema_slope = (e - e[k]) / (k * ta.atr(len))` with `e = ta.ema(src, len)`. This is the EMA slope in ATRs per bar, so it is comparable across symbols.

### 2.8 `distance_to`

```
fn ml.features.distance_to(level: series<float<px>>, atr_len: simple int = 14) -> series<float>
   [stateful] [warmup: atr_len]
```

Formula: `distance_to = (close - level) / ta.atr(atr_len)`. Positive when price is above the level. `level` is a price series (for example a supply/demand zone, or the previous session's high).

### 2.9 Time features

```
fn ml.features.time_of_day_sin(tz: string = "UTC") -> series<float>   // no state, no warmup
fn ml.features.time_of_day_cos(tz: string = "UTC") -> series<float>
fn ml.features.day_of_week(tz: string = "UTC", days: simple int = 7) -> array<series<float>>
```

| Function | Formula |
| --- | --- |
| `time_of_day_sin` | `sin(2 * pi * m / 1440)`, where `m` is the number of minutes since 00:00 in time zone `tz` at the current bar's open time |
| `time_of_day_cos` | `cos(2 * pi * m / 1440)` |
| `day_of_week` | One-hot vector of length `days`. `days = 7`: Monday is index 0 ... Sunday is 6. `days = 5`: Monday to Friday; weekend bars give all zeros |

`tz` must be declared explicitly to earn the portability score (spec §19: no dependence on the broker server's time). Uses the pinned `math.sin`/`math.cos` (spec §12).

**Normalized list and hash.** Combine features with `ml.features.spec([...])` to get a `feature_spec_hash` to compare with `metadata.feature_spec_hash`:

```
fn ml.features.spec(items: array<string>) -> string
   // items are description strings such as "returns(close,1)", "zscore(close,20)"; returns the hash of the list (below)
```

**Custom features (decisions 1.50, 1.88).** A custom feature declares itself with `ml.features.spec(name, version, inputs, params)`. `version` is the feature's formula version: any change to the formula of the function that computes it must raise `version`, so the hash changes and train/serve skew is detected.

```
fn ml.features.spec(name: string, version: int, inputs: array<string>, params: map<string, float>) -> string
   // returns the hash of {name, version, inputs, params} (below)
```

**How the hash is computed (decision 1.88).** Both forms hash a JSON value written in canonical form, so Glot and the Python SDK produce the same string without any whitespace or ordering rules of their own:

1. Build the JSON value. List form: a JSON array of the `items` strings in the given order. Custom form: the object `{"inputs": [...], "name": ..., "params": {...}, "version": ...}`, with `inputs` in the given order, `params` as a JSON object of numbers, and `version` as a JSON integer.
2. Serialize it with the JSON Canonicalization Scheme (RFC 8785): object members sorted by key (UTF-16 code units), no insignificant whitespace, strings with the minimal escapes, numbers in the ECMAScript shortest round-trip form of the `float64` value (`1.0` is written `1`, `0.5` stays `0.5`).
3. Hash the UTF-8 bytes of the result with SHA-256 and return 64 lowercase hexadecimal characters.

Strings are hashed exactly as written: `"returns(close,1)"` and `"returns(close, 1)"` are different features. A `params` value that is `na` or not finite has no JSON form and is run-time error `GLT-E0904`.

```
ml.features.spec("session_range", 2, ["high", "low"], {"len": 20.0})
// hashes {"inputs":["high","low"],"name":"session_range","params":{"len":20},"version":2}
```

### 2.10 Preventing future-data leakage

The compiler checks two layers before it allows a program that uses `ml` to be packaged:

| Check | What it does | Error |
| --- | --- | --- |
| **No unclosed bars.** Dependency analysis: every series that flows into `predict` must depend only on closed bars (`calc_on = close`) or on index `[1]` and older (`calc_on = tick`). Higher-timeframe features must go through `data.series(..., lookahead = off)` | Compile | `GLT-E0905` |
| **No look-ahead inside the feature itself.** Every `ml.features.*` reads only `[0]` and older; computing over the whole set (such as a `zscore` using the mean of all history) is forbidden | Function design | not applicable |
| **No refitting parameters on run-time data.** `ml.scaler` uses frozen parameters (§3); there is no run-time `fit` function | Function design | not applicable |
| **Out-of-sample range does not overlap the training range.** `oos_range` must come after `train_range` (an isolation gap is allowed) | Packaging | `GLT-E0906` |
| **Training/run feature match.** The SDK reruns features in Glot on a sample of bars and compares with the Python features (relative error ≤ 1e-9) | SDK at export | `leakage_check = false` on mismatch |

The SDK check also cuts training labels correctly (a label that uses the next `n` bars must leave an `n`-bar gap between the training and test sets; "purging"), but that lives outside Glot.

---
