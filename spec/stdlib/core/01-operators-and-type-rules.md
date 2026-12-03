# Glot 0.2 Core Library: Types, Operators and Utilities: 1. Operators and type rules

Part of [core.md](../core.md) (index, conventions and contents).

## 1. Operators and type rules

### 1.1 Types and labels

| Type | Representation | Notes |
| --- | --- | --- |
| `int` | 64-bit signed integer | Overflow is error `GLT-E0218` |
| `float` | IEEE 754 binary64, unlabeled (unitless number) | NaN is never observable; see §1.4 |
| `float<px>` | `float` carrying the price-level label | `close`, `ta.ema(close, 20)` |
| `float<dist>` | price distance | `ta.atr(14)`, `high - low` |
| `float<pct>` | percentage, stored as a ratio (`1.5%` is 0.015) | `1.5%` |
| `float<money>` | the `float` image of `money`, in the currency's major unit | result of `m.to_float()` |
| `float<qty>` | the `float` image of `qty` | result of `q.to_float()` |
| `price` | 128-bit integer in units of the symbol's price step (§2.5) | `position.avg_price`, order prices |
| `money` | 128-bit integer in the currency's smallest unit (§2.6) | `account.equity`, `position.pnl` |
| `qty` | 128-bit integer in units of the symbol's quantity step (§2.7) | `position.size` |
| `bool` | `true` / `false` | |
| `string` | immutable UTF-8 | |
| `bytes` | immutable byte sequence | `len()`, `slice()`, `to_base64()` (decision 1.8); see §4.6 |
| `time` | Unix milliseconds UTC, 64-bit `int` | |
| `duration` | milliseconds, signed | `30s 5m 2h 1d` |
| `timeframe`, `symbol`, `color` | dedicated types | no implicit conversion to numbers |
| `T?` | `T` or `na` | |
| `weak<T>` | non-owning reference to a `class` instance | back-references; see §10.2 |
| `series<T>` | per-bar series | §1.7 |

`float<U>` is a compile-time label and costs nothing at run time. `price`, `money`, `qty` are real run-time types with fixed precision.

### 1.2 Arithmetic operators

The "Result" column is a type. Any combination not in the tables is a compile error: `GLT-E0801` (operation with the wrong units), `GLT-E0803` (adding `money` to `float`).

**Unitless numbers**

| Operator | Left, right | Result | Notes |
| --- | --- | --- | --- |
| `+ - *` | `int, int` | `int` | overflow checked, `GLT-E0218` |
| `/` | `int, int` | `float` | true division; a zero denominator is `GLT-E0214` |
| `%` | `int, int` | `int` | sign follows the dividend (as in Rust, C); a zero denominator is `GLT-E0214` |
| `+ - * /` | `float, float` or mixed with `int` | `float` | `int` is promoted to `float` (§1.3) |
| `%` | `float, float` | `float` | exact IEEE `fmod`; a 0.0 denominator gives `na` |
| `-x`, `+x` | `int` / `float<U>` / `duration` | same type | `-` of the smallest `int` is `GLT-E0218` |

**Label `px`** (price level, translation operations)

| Operator | Left, right | Result |
| --- | --- | --- |
| `-` | `px, px` | `dist` |
| `+ -` | `px, dist` | `px` |
| `+` | `dist, px` | `px` |
| `* /` | `px, unitless number` | `px` (decision 1.21) |
| `*` | `unitless number, px` | `px` |
| `/` | `px, px` | unitless number (ratio) |
| `*` | `px, pct` | `dist` |
| `+ *` on `px,px`; `px ± unitless number`; `px ± pct`; `px ± money`; `dist - px` | | **error `GLT-E0801`** |

**Additive labels: `dist`, `pct`, `money`, `qty`** (collectively `U`)

| Operator | Left, right | Result |
| --- | --- | --- |
| `+ -` | `U, U` (same label) | `U` |
| `* /` | `U, unitless number` | `U` |
| `*` | `unitless number, U` | `U` |
| `/` | `U, U` (same label) | unitless number |
| `/` | `dist, px` | unitless number |
| `*` | `dist, pct`; `money, pct`; `qty, pct` | `dist`; `money`; `qty` |
| `%` | `U, U` | `U` |
| `U ± unitless number`, `U * U` (other than `pct`), `U ± U'` with different labels | | **error `GLT-E0801`** |

**Fixed types** (details in §2)

| Operator | Left, right | Result | Notes |
| --- | --- | --- | --- |
| `+ -` | `price, dist` | `price` | `dist` is rounded to the nearest price step |
| `+` | `dist, price` | `price` | |
| `-` | `price, price` | `dist` | same symbol; computed exactly, then converted to the nearest `float` |
| `-` | `price, px` and `px, price` | `dist` | exact (rational), no implicit conversion (decision 1.22) |
| `+ -` | `money, money` | `money` | same currency; different currencies: `GLT-E0801` |
| `* /` | `money, unitless number`; `money, pct` | `money` | rounded to the nearest smallest unit |
| `/` | `money, money` | `float` | ratio, same currency |
| `+ -` | `qty, qty` | `qty` | |
| `* /` | `qty, unitless number` | `qty` | rounded **toward 0** to the quantity step |
| `/` | `qty, qty` | `float` | |
| `money ± float`, `price ± price`, `price * x`, `qty * price`, `money * money` | | **error** | `GLT-E0803` for `money ± float`, `GLT-E0801` for the rest. To convert `qty × price` to money use `symbol_info()` (`contract_size`, `tick_value`, `point_value`; `data-and-trading.md` §2.4) because the contract size and currency are needed |

**Time**

| Operator | Left, right | Result |
| --- | --- | --- |
| `-` | `time, time` | `duration` |
| `+ -` | `time, duration` | `time` |
| `+` | `duration, time` | `time` |
| `+ -` | `duration, duration` | `duration` |
| `* /` | `duration, unitless number` | `duration` (rounded to the nearest millisecond) |
| `/` | `duration, duration` | `float` |
| `%` | `duration, duration` | `duration` |
| `time + time`, `time * x`, `duration ± number` | | **error `GLT-E0801`** |

**Strings**

| Operator | Left, right | Result |
| --- | --- | --- |
| `+` | `string, string` | `string` (concatenation) |
| `+` between `string` and another type | | error; use interpolation `"{x}"` or `str.to_string` |

`bool`, `color`, `symbol`, `timeframe` have no arithmetic operators.

### 1.3 Conversions

**Implicit, one direction only: `int` to `float`.** A 64-bit integer converts to `float` by rounding to nearest (ties to even); values above 2^53 lose precision. `int` to `float` does not add a label: `close + 1` is still `GLT-E0801`. There are no other implicit conversions: `price` to `float<px>`, `float` to `price`, `bool` to number, `float` to `int` must all be written explicitly.

**Explicit**

```
fn float(x: int | float | price | qty) -> float<U>
   [na: na → na]
   [reference: Pine v6 float() · MQL5 (double)x]
fn int(x: float) -> int
   [na: na → na]
   [reference: Pine v6 int() · MQL5 (int)x, (long)x]
```

- `float(x)` keeps the label: `float(position.avg_price)` is `float<px>`. For a value that is already `float`, nothing changes.
- `int(x)` **rounds toward 0**: `int(2.9) = 2`, `int(-2.9) = -2`. It accepts only an unlabeled `float`; a labeled value must first be stripped with `.raw`. If `x` is `±inf` or outside the `int` range, the error is `GLT-E0218`.
- Other rounding: `math.round`, `floor`, `ceil`, `trunc` (§3) return `float`; for an `int` wrap as `int(math.round(x))`.
- `string` to number: `str.to_number`. Number to `string`: `str.to_string` or interpolation.
- `price(x)`, `qty(x)`, `money(x, cur)`: §2.

### 1.4 `float` and special values

- NaN is **never** observable. A calculation that would produce NaN returns `na`: `0.0/0.0`, `inf - inf`, `sqrt(-1)`, `log(-1)`.
- `x / 0.0` with finite `x` returns `na` (not ±inf). `int / 0` is error `GLT-E0214` (§1.5). (decision 1.18)
- Overflow out of finite `float` (a result above 1.797e308) returns `na`. The only source of infinity is the constants `math.inf` and `-math.inf`; comparisons, `min`, `max` work normally with them. (decision 1.18)
- `-0.0` and `0.0` compare equal; string formatting always prints `0`.
- `==` on `float` compares the exact bit value (no tolerance). Use `math.abs(a - b) <= eps` when needed.

### 1.5 Integer division and overflow

- `int / int` always yields `float`. A zero denominator is run-time error `GLT-E0214`, even though the result is `float` (dividing an `int` by 0 is almost always a logic error). Dividing a `float` by 0.0 gives `na`.
- `int % int` with a zero denominator: `GLT-E0214`.
- Integer division: `math.idiv(a, b)` (truncates toward 0) and `math.mod(a, b)` (remainder with the sign of `b`), see §3.
- Addition, subtraction, multiplication, negation, `abs`, integer `pow`, `sum` of `int`: any result outside `[-2^63, 2^63 - 1]` is run-time error `GLT-E0218`, with no wraparound. The error stops the current bar (for a live-money bot the session is handled as in spec §13).
- An `int` constant that overflows in source code is a compile error with the same code.

### 1.6 Comparison, `na`, `??`, logic

| Operator | Operands | Notes |
| --- | --- | --- |
| `== !=` | same type and same label | `int` with `float` promotes the `int`; `bool`, `string`, `time`, `duration`, `price`, `money`, `qty`, `color`, `symbol`, `timeframe`, `enum`, `struct` are usable |
| `< > <= >=` | `int`, `float<U>`, `price`, `money`, `qty`, `time`, `duration`, `string`, `enum` | `string` compares by Unicode code point; `enum` by declaration order; `bool`, `color`, `symbol`, `timeframe`, `struct` have no ordering |
| different labels | `close > ta.rsi(close, 14)` | error `GLT-E0802` |
| `money` of different currencies | `usd_money > eur_money` | error `GLT-E0802` |
| `price` with `float<px>` | `close > position.avg_price` | allowed; compared exactly (rational), no rounding (decision 1.22) |
| `price` of two different symbols | | error `GLT-E0802` (compile time if known, otherwise run time) |

**`na` and comparison.** Every comparison (`== != < > <= >=`) where one side is `na` yields `false`, including `na != na`. Use `x is na` and `x is not na` to test. A comparison result is always a plain `bool`, never `na`. (decision 1.19)

**`??`** (`na` coalescing):

```
fn ??(x: T?, d: T) -> T       // x ?? d
   [na: if x is na return d; d must never be na for a non-optional type T]
   [reference: Pine v6 nz(x, d) · MQL5 (x == EMPTY_VALUE ? d : x)]
```

`x` and `d` must have the same type and the same label. `a ?? b ?? c` associates left. If the left side can never be `na` (a non-optional type that is not a series), the compiler warns.

**Logic.** `and`, `or`, `not` accept only `bool`. `and`, `or` short-circuit (the right side is skipped when the result is already known). A `bool?` whose value is `na` acts as `false` in `and` / `or` (decision 1.19). Because short-circuiting creates a hidden branch, calling a `[stateful]` function on the right side of `and`, `or`, `??`, or in a branch of `cond ? a : b` is also `GLT-E0201`, the same as in an `if` branch (decision 1.20; an extension of spec §7.1). Fix: compute outside, then use the result.

**Ternary.** `c ? a : b`: `c` must be `bool`; `a` and `b` have the same type (`int` with `float` promotes to `float`) and the same label.

**Ranges.** `a..b` is for `int` only and is **half-open** `[a, b)` (excludes `b`); `a..=b` **includes** `b`, that is `[a, b]`. `a..a` is empty; `a..=a` has exactly one element; `b < a` is empty (no counting down). Pine `for i = 0 to n` (inclusive of `n`) converts to `for i in 0..=n`. `for i in a..b`, `forall(x in a..=b)` and `match` with ranges all follow this convention.

### 1.7 Time-series operator

```
x[n]            // the value of x n bars ago; x[0] = current bar
```

- `n` is an `int` ≥ 0. A negative constant is compile error `GLT-E0211` (looking into the future is forbidden). If there is not enough history the result is `na`.
- `n` is a constant or `simple int`: the history depth is inferred automatically. A dynamic `n` (changes per bar) not passed through `history`: error `GLT-E0202`.
- `(a + b)[1]` is valid: the compiler creates a hidden series for the expression. If that expression contains a `[stateful]` function, it must still be evaluated every bar (rule `GLT-E0201`).
- `x[n]` with `n` equal to `na` gives `na`.
- An index `a[i]` on an **array** is array access (§7), not a time series; the compiler distinguishes them by the type of `a`.

```
fn history(x: series<T>, max: simple int) -> history<T>
   [stateful] [warmup: 0]
   [na: h[i] with i ≥ the number of bars available gives na]
   [reference: Pine v6 x[i] with dynamic i · MQL5 buffer index iClose(...,i)]
```

`h[i]` returns the value `i` bars ago, and `i` may be dynamic. `max` is the cap, `1 ≤ max ≤ 50,000` (not above the resource level's "maximum history", spec §13). `i > max` or `i < 0` is run-time error `GLT-E0211`. `history` must be created outside branches (rule `GLT-E0201`).

```glot
let h = history(close, max = 500)
let n = int(ta.atr(14) / (0.5 * dist.points(1)))     // e.g. a dynamic index
let past = h[math.min(n, 500)]
```

**Crossing.**

```
a crosses_over b      // a[1] <= b[1] and a > b
a crosses_under b     // a[1] >= b[1] and a < b
a crosses b           // crosses_over or crosses_under
   [na: if any of a, b, a[1], b[1] is na, false]
   [reference: Pine v6 ta.crossover/ta.crossunder/ta.cross · MQL5 comparing Buffer[1] with Buffer[0]]
```

- `a` and `b` have the same type and the same label (`px` with `px`, unitless with unitless); different labels are `GLT-E0802`. One side may be a constant: `rsi crosses_over 30` (the constant is lifted to a constant series, `b[1] = b`).
- The first bar is always `false` (there is no `[1]`).
- `price` or `float<px>` can be mixed as in ordinary comparison.
- Each side is an expression evaluated every bar; the same `[stateful]` rules as `x[n]` apply.

---
