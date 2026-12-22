# Glot 1.0 Core Library: Types, Operators and Utilities: 3. `math`

Part of [core.md](../core.md) (index, conventions and contents).

## 3. `math`

**Labels.** Functions preserve the input label: `abs`, `min`, `max`, `clamp`, `round`, `round_to_step`, `floor`, `ceil`, `trunc`, `hypot`, `mod`, `idiv` (written as `T` in the signature). Transcendental functions (`sqrt`, `pow`, `exp`, `log*`, trigonometric, `cbrt`) accept only unlabeled `float`; passing a labeled number is `GLT-E0801`, strip the label with `.raw` if truly needed.

**Domain.** Outside the defined domain the result is `na` (`sqrt(-1)`, `log(0)`, `log(-1)`, `asin(2)`, `pow(-8, 0.5)`, `acosh` etc.); overflow out of finite `float` also gives `na` (§1.4). Every function given `na` returns `na`.

**Pinned software libm, no FMA.** Transcendental functions use one portable software math library pinned per compiler version (the reference implementation uses a port of musl `libm`), not the operating system's math functions, the CPU's (`x87`, SVML, `libm.dylib`) or fused multiply-add (FMA) instructions. Generated code must not use hardware FMA instructions, even when optimizing (spec §12). `abs`, `floor`, `ceil`, `trunc`, `sqrt`, `%` (fmod), `min`, `max`, `round` alone are exact per IEEE (they give the correctly rounded result) and do not depend on the `libm` version. The remaining functions have a maximum error of 1 ulp and the result is defined **as the result of the pinned `libm` version**; changing the `libm` version means changing the compiler version, and the conformance run must be repeated. The conformance test vectors store the bit-exact value for each function.

### 3.1 Basics

```
fn math.abs(x: T) -> T                       where T: int | float<U> | dist | duration
   [na: na → na] [reference: Pine v6 math.abs · MQL5 MathAbs]
fn math.sign(x: int | float<U>) -> float
   [na: na → na] [reference: Pine v6 math.sign · MQL5 (none)]
fn math.min(a: T, b: T, ...rest: T) -> T     where T: Ord
   [na: any argument na → na] [reference: Pine v6 math.min · MQL5 MathMin]
fn math.max(a: T, b: T, ...rest: T) -> T     where T: Ord
   [na: any argument na → na] [reference: Pine v6 math.max · MQL5 MathMax]
fn math.clamp(x: T, lo: T, hi: T) -> T       where T: Ord
   [na: any argument na → na; lo > hi → GLT-E0211] [reference: Pine v6 (none) · MQL5 MathMax(lo, MathMin(x, hi))]
```

- `sign` gives `-1.0`, `0.0` or `1.0` (unlabeled).
- `abs(int)` of the smallest value: `GLT-E0218`.
- `min`/`max` accept ≥ 2 arguments of the same type and label; `int` mixed with `float` gives `float`. `Ord` includes `int`, `float<U>`, `price`, `money` (same currency), `qty`, `time`, `duration`, `string`, `enum`. `min(1, na)` gives `na` (unlike old Pine; consistent with the `na` rule).
- Single-argument array versions: `array.min`, `array.max` (§7).

### 3.2 Rounding

```
fn math.round(x: T, digits: int = 0) -> T    where T: float<U>
   [na: na → na; digits outside [-15, 15] → GLT-E0211] [reference: Pine v6 math.round · MQL5 MathRound]
fn math.round_to_step(x: T, step: S, mode = nearest) -> T    where T: float<U>, S: float<dist> if T is px, otherwise S has the same label as T
   [na: na → na; step ≤ 0 or mode = toward_safety → GLT-E0211] [reference: Pine v6 math.round_to_mintick · MQL5 NormalizeDouble + _Point]
fn math.floor(x: T) -> T                     where T: float<U>
   [reference: Pine v6 math.floor · MQL5 MathFloor]
fn math.ceil(x: T) -> T                      where T: float<U>
   [reference: Pine v6 math.ceil · MQL5 MathCeil]
fn math.trunc(x: T) -> T                     where T: float<U>
   [reference: Pine v6 int() · MQL5 (long)x]
```

- `round(x)` and `round(x, digits)`: **nearest, exact halves go away from 0** (`round(2.5) = 3`, `round(-2.5) = -3`). Computed exactly: take the exact binary value of `x`, multiply by 10^digits with rational numbers, round, divide back, then convert to the nearest `float`. Therefore `round(1.005, 2)` gives `1.0` (the true binary value of `1.005` is 1.00499999999999989...), unlike multiplying and dividing in `float`. This may differ from Pine on near-half cases; those cases are listed in conformance (decision 1.24).
- A negative `digits` rounds to tens, hundreds: `round(1234.0, -2) = 1200.0`.
- `round_to_step(x, step, mode)`: a multiple of `step`, computed exactly (decision 1.127). `step` is read as the decimal number it stands for: the shortest decimal that converts back to the same `float` (so `0.01` is exactly 1/100, as a catalog's `qty_step` or `tick_size` is written); `x` is read as its exact binary value, as in `round` and `price(...)` (§2.4). The quotient `x / step` is computed exactly as a rational number and rounded to a whole number `n` by `mode`: `nearest` (default; exact halves away from 0), `up` (toward +∞) or `down` (toward −∞); `toward_safety` needs a side and is only for `price(...)`. The result is the exact decimal `n × step` converted to the nearest `float` (ties to even), so printing it with the step's decimal places shows exactly `n × step`. Returns a labeled `float` so it works with any grid; for a real `price` or `qty` use `price(x)` or `qty(x)` (§2.5, §2.7), which round the same way.
- Because `x` is read exactly, a value just below a multiple stays below it: `round_to_step(0.285, 0.01) = 0.28` (the `float` nearest 0.285 is 0.28499999999999998...), and `round_to_step(0.7, 0.1, mode = down) = 0.6` (0.69999999999999996...). To floor a computed value that may sit a rounding error below a multiple, add a small tolerance yourself: `round_to_step(x + step * 1e-9, step, mode = down)`.
- `floor`, `ceil`, `trunc` return `float` (not `int`); for an `int` wrap with `int(...)`.

```glot
let lot = math.round_to_step(raw_lot, 0.01)            // float -> multiple of 0.01
let lvl = math.round_to_step(close, dist.price(0.5))   // 0.5 grid
```

### 3.3 Integer division and remainder

```
fn math.idiv(a: int, b: int) -> int
   [na: b = 0 → GLT-E0214; overflow → GLT-E0218] [reference: Pine v6 int(a/b) · MQL5 a / b (integers)]
fn math.mod(a: T, b: T) -> T                 where T: int | float<U>
   [na: b = 0 with int → GLT-E0214; with float → na] [reference: Pine v6 a % b (Pine remainder has the sign of a) · MQL5 MathMod]
```

- `idiv` truncates toward 0 (`idiv(-7, 2) = -3`). The `%` operator keeps the sign of the dividend (`-7 % 2 = -1`); `math.mod` gives the remainder **with the sign of `b`** (`mod(-7, 2) = 1`), usable for cyclic computations.

### 3.4 Powers, exponentials, logarithms

```
fn math.sqrt(x: float) -> float
   [na: x < 0 → na] [reference: Pine v6 math.sqrt · MQL5 MathSqrt]
fn math.cbrt(x: float) -> float
   [reference: Pine v6 (math.pow(x, 1/3) only for x ≥ 0) · MQL5 (none)]
fn math.pow(x: float, y: float) -> float
   [na: x < 0 with non-integer y → na; 0^0 = 1; 0^y with y < 0 → na] [reference: Pine v6 math.pow · MQL5 MathPow]
fn math.exp(x: float) -> float
   [na: overflow → na] [reference: Pine v6 math.exp · MQL5 MathExp]
fn math.log(x: float) -> float
   [na: x ≤ 0 → na] [reference: Pine v6 math.log · MQL5 MathLog]
fn math.log10(x: float) -> float
   [na: x ≤ 0 → na] [reference: Pine v6 math.log10 · MQL5 MathLog10]
fn math.log2(x: float) -> float
   [na: x ≤ 0 → na] [reference: Pine v6 (math.log(x)/math.log(2)) · MQL5 MathLog2]
fn math.hypot(a: T, b: T) -> T               where T: float<U>
   [na: overflow → na] [reference: Pine v6 math.sqrt(a*a + b*b) · MQL5 (none)]
```

- `sqrt` is exact per IEEE. `pow(x, y)` uses `libm::pow`; special cases: `pow(x, 0) = 1`, `pow(1, y) = 1`; a result too large for `float` is `na` (§1.4).
- `pow(x, n)` with a small constant `int` `n` still calls `libm::pow` (no expansion into repeated multiplication) so results are consistent.
- `hypot` is computed without intermediate overflow, following `libm`.

### 3.5 Trigonometric and hyperbolic

```
fn math.sin(x: float) -> float          [reference: Pine v6 math.sin · MQL5 MathSin]
fn math.cos(x: float) -> float          [reference: Pine v6 math.cos · MQL5 MathCos]
fn math.tan(x: float) -> float          [reference: Pine v6 math.tan · MQL5 MathTan]
fn math.asin(x: float) -> float         [na: |x| > 1 → na] [reference: Pine v6 math.asin · MQL5 MathArcsin]
fn math.acos(x: float) -> float         [na: |x| > 1 → na] [reference: Pine v6 math.acos · MQL5 MathArccos]
fn math.atan(x: float) -> float         [reference: Pine v6 math.atan · MQL5 MathArctan]
fn math.atan2(y: float, x: float) -> float
   [na: atan2(0, 0) = 0 per libm, not na] [reference: Pine v6 (none) · MQL5 MathArctan2]
fn math.sinh(x: float) -> float         [na: overflow → na] [reference: Pine v6 (none) · MQL5 MathSinh]
fn math.cosh(x: float) -> float         [na: overflow → na] [reference: Pine v6 (none) · MQL5 MathCosh]
fn math.tanh(x: float) -> float         [reference: Pine v6 (none) · MQL5 MathTanh]
fn math.todegrees(r: float) -> float
   [reference: Pine v6 math.todegrees · MQL5 r * 180 / M_PI]
fn math.toradians(d: float) -> float
   [reference: Pine v6 math.toradians · MQL5 d * M_PI / 180]
```

- Angles are in radians. `sin`, `cos`, `tan` accept any `float` (with exact argument reduction, as in `libm`); every `float` is finite (§1.4).
- `todegrees(r) = r * (180.0 / pi)` and `toradians(d) = d * (pi / 180.0)`, computed in exactly this order (the constant `180.0 / pi` is computed once, not merged).

### 3.6 Constants

| Constant | Value (`float`) |
| --- | --- |
| `math.pi` | 3.141592653589793 |
| `math.e` | 2.718281828459045 |
| `math.phi` | 1.618033988749895 |
| `math.int_max`, `math.int_min` | 9223372036854775807, -9223372036854775808 |
| `math.float_max` | 1.7976931348623157e308 |
| `math.epsilon` | 2.220446049250313e-16 (distance to the next number above 1.0) |

### 3.7 `na` and numeric safety

```
fn math.nz(x: T?, d: T = 0) -> T             where T: int | float<U>
   [reference: Pine v6 nz · MQL5 (x == EMPTY_VALUE ? d : x)]   // x ?? d; nz(x) gives 0 with the same label
fn math.is_finite(x: float) -> bool
   [na: na → false] [reference: Pine v6 (none) · MQL5 MathIsValidNumber]
fn math.safe_div(a: T, b: T, default: S) -> S    where T: float<U>, S: float (T/T is a unitless number)
   [na: b = 0 or a/b is na → default] [reference: Pine v6 (b == 0 ? d : a / b) · MQL5 (b == 0 ? d : a / b)]
fn math.fix_range(x: float, lo: float, hi: float, fallback: float) -> float
   [na: x outside [lo, hi] or na → fallback] [reference: Pine v6 (none) · MQL5 (none)]
```

`is_finite(x)` is true when `x` is not `na`; since Glot has no infinity (§1.4, decision 1.114) it is the same as `x is not na`, and is kept for code converted from MQL5 `MathIsValidNumber`. To test for `na` use `x is na` (there is no `is_na` function).

### 3.8 Array sum and average

```
fn math.sum(a: array<T>) -> T                where T: Num (excluding px)
   [na: skips na elements; empty array → 0 of the same type] [reference: Pine v6 math.sum (series) / array.sum · MQL5 (loop)]
fn math.avg(a: array<T>) -> T?               where T: Num | float<px>
   [na: skips na elements; no elements left → na] [reference: Pine v6 math.avg / array.avg · MQL5 (loop)]
fn math.avg(a: T, b: T, ...rest: T) -> T     where T: Num | float<px>
   [na: any argument na → na] [reference: Pine v6 math.avg(a, b, ...) · MQL5 ((a + b + ...) / n)]
```

The array forms are aliases of `array.sum` and `array.avg` (§7.5). The variadic `math.avg(a, b, ...)` takes two or more values of one type and label, sums them left to right with a single accumulator and divides by their count; unlike the array form it does not skip `na`, so it equals `(a + b + ...) / n` written out, which is also valid for `px` (decision 1.73, §1.2). Summation is in increasing index order, with a single accumulator, no compensated summation and no grouping (see `array.sum`).

### 3.9 Deterministic random numbers

**Algorithm: PCG32 (PCG-XSH-RR, 64-bit state, 32-bit output).** Every addition and multiplication is wrapping `u64`. The generator is per call site and seeded on first call (decision 1.35).

```
init(seed: int):
    initstate = seed as u64                      // interpreted bitwise from the 64-bit int
    initseq   = 0xDA3E39CB94B95BDB
    state = 0
    inc   = (initseq << 1) | 1
    state = state * 6364136223846793005 + inc    // step
    state = state + initstate
    state = state * 6364136223846793005 + inc    // step

next_u32():
    old   = state
    state = old * 6364136223846793005 + inc
    xorshifted = (((old >> 18) ^ old) >> 27) as u32
    rot        = (old >> 59) as u32
    return rotate_right_32(xorshifted, rot)
```

**Deriving values:**

- `float` in `[0, 1)`: `a = next_u32() >> 5` (27 bits), `b = next_u32() >> 6` (26 bits); the result is `(a * 67108864 + b) / 9007199254740992.0` (a·2^26 + b divided by 2^53, exact).
- `int` in `[lo, hi]` (both ends included), `range = hi - lo + 1` (computed in `u64`): if `range ≤ 2^32` use unbiased rejection sampling: `threshold = (2^32 - range) % range`; loop `r = next_u32()` until `r ≥ threshold`, then `lo + (r % range)`. If `range > 2^32` use `r = (next_u32() << 32) | next_u32()` with `threshold = (2^64 - range) % range` (wrapping subtraction on `u64`). The full range `[int_min, int_max]` (range = 2^64) uses `r` directly. The number of `next_u32` calls follows exactly these rules, so the sequence is identical across implementations.

```
fn math.random(seed: int) -> float
   [stateful] [na: seed na → error GLT-E0211]
   [reference: Pine v6 math.random(min, max, seed) · MQL5 MathSrand/MathRand]
fn math.random_int(seed: int, lo: int, hi: int) -> int
   [stateful] [na: lo > hi → GLT-E0211]
   [reference: Pine v6 math.random(min, max, seed) · MQL5 MathRand() % n]
fn math.rng(seed: int) -> Rng
   [reference: Pine v6 (none) · MQL5 (none)]
fn Rng.next_float(self) -> float             // [0, 1), changes the Rng state
fn Rng.next_int(self, lo: int, hi: int) -> int
fn Rng.next_u32(self) -> int                 // 0 ... 4,294,967,295
```

- `math.random(seed)`, `math.random_int(seed, ...)` are `[stateful]` functions: each **call site** has its own PCG32 stream, initialized on the first call with that call's `seed` (the `seed` argument of later calls is ignored), and each call takes the next value. The same `seed` at two call sites gives the same sequence. Inside an `each` block, each symbol has its own stream. On a not-yet-closed bar, the state is restored to the start of the bar on every tick, like `var` (spec §5), so the result does not change when ticks repeat.
- To get many values in one bar or to share a generator: `let r = math.rng(42)` creates an `Rng` object (a `class`, passed by reference), then `r.next_float()`. Create the `Rng` in `var` or `on_init`.
- There is **no** other source of randomness: no clock, no operating-system source.

```glot
var rng = math.rng(7)                      // deterministic PCG32 stream
let jitter = rng.next_float() * 0.2        // [0, 0.2)
let pick = math.random_int(seed = 7, lo = 1, hi = 6)
```

Impure functions in this section: 2 `[stateful]` functions and the `Rng` object.

---
