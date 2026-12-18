# Glot 0.3 Core Library: Types, Operators and Utilities: 7. `array<T>`

Part of [core.md](../core.md) (index, conventions and contents).

## 7. `array<T>`

An ordered array with a variable size, indexed from 0.

- **Creation:** `array.new<T>(n, init)`, `array<T>()` (an empty array, as in spec §4.5), `array.from(a, b, c)`, or the literal `[1, 2, 3]`.
- **Access:** `a[i]` reads, `a[i] = v` writes; equivalent to `a.get(i)`, `a.set(i, v)`. An index outside `[0, size)` (including negative) is run-time error `GLT-E0213`; **a negative index does not count from the end**. An index that is `na` is also `GLT-E0213`, for reading and for writing; only `get_or` returns its default (decision 1.111). This differs from a history index, where `x[na]` gives `na` (§1.7).
- **Size limit: 100,000 elements** (provisional, decision 3.7). Exceeding it on creation or when adding is error `GLT-E0217`. Note: memory is still capped per resource level (spec §13).
- **Copying:** an array is a **reference object**: `let b = a` points to the same array; changes through `b` are visible through `a`. Copy with `a.copy()` (a shallow copy: `struct` elements are copied by value, `class` elements keep the same reference, see §10). `let` only forbids reassigning the name, not modifying the contents.
- **Keeping across bars:** an array declared with `var` persists across bars; on a not-yet-closed bar, the contents are restored to the start of the bar on every tick (like `var`), while `varip` does not restore (spec §5).
- **Iteration:** `for x in a` or `for i, x in a`. Changing the **structure** of the array being iterated (`push`, `pop`, `insert`, `remove`, `clear`, `sort`; `reverse` also counts since it changes order) inside the loop body is run-time error `GLT-E0211`; assigning `a[i] = v` is allowed.
- **`na`:** an element that is `na` is stored as an ordinary value (`array<float>`). Statistics functions (`sum`, `avg`, `min`, `max`, `median`, `stdev`, `variance`, `percentile`) **skip `na` elements**, unlike the `na` propagation of single operations; when no elements remain, `sum` is 0 (of the same type) and the other functions return `na` (decision 1.36).
- Functions that take a lambda (`map`, `filter`, `reduce`, `sort_by`) **must be pure**: do not call `[stateful]` functions inside the lambda (the lambda runs a variable number of times, `GLT-E0201`); a lambda can **read** outer variables but not assign them.

### 7.1 Creation and size

```
fn array.new<T>(n: int = 0, init: T = na) -> array<T>
   [na: n < 0 → GLT-E0211; n > 100,000 → GLT-E0217; init na with a non-optional T → "T?" required]
   [reference: Pine v6 array.new<type>(size, initial_value) · MQL5 ArrayResize + ArrayInitialize]
fn array.from(...items: T) -> array<T>
   [na: ≥ 1 element, same type; over 100,000 → GLT-E0217] [reference: Pine v6 array.from · MQL5 (array initializer {a, b})]
fn array.size(a: array<T>) -> int
   [reference: Pine v6 array.size · MQL5 ArraySize]
fn array.is_empty(a: array<T>) -> bool
   [reference: Pine v6 (size == 0) · MQL5 (ArraySize == 0)]
fn array.clear(a: array<T>) -> void
   [reference: Pine v6 array.clear · MQL5 ArrayFree]
fn array.copy(a: array<T>) -> array<T>
   [reference: Pine v6 array.copy · MQL5 ArrayCopy]
```

### 7.2 Access and modification

```
fn array.get(a: array<T>, i: int) -> T
   [na: i outside [0, size) → GLT-E0213] [reference: Pine v6 array.get · MQL5 a[i]]
fn array.get_or(a: array<T>, i: int, default: T) -> T
   [na: i out of range returns default, no error] [reference: Pine v6 (none) · MQL5 (none)]
fn array.set(a: array<T>, i: int, v: T) -> void
   [na: i outside [0, size) → GLT-E0213] [reference: Pine v6 array.set · MQL5 a[i] = v]
fn array.push(a: array<T>, v: T) -> void
   [na: size = 100,000 → GLT-E0217] [reference: Pine v6 array.push · MQL5 ArrayResize + assignment]
fn array.pop(a: array<T>) -> T
   [na: empty array → GLT-E0213] [reference: Pine v6 array.pop · MQL5 (ArrayResize to shrink)]
fn array.insert(a: array<T>, i: int, v: T) -> void
   [na: i outside [0, size] → GLT-E0213; full → GLT-E0217] [reference: Pine v6 array.insert · MQL5 ArrayInsert]
fn array.remove(a: array<T>, i: int) -> T
   [na: i outside [0, size) → GLT-E0213] [reference: Pine v6 array.remove · MQL5 ArrayRemove]
fn array.first(a: array<T>) -> T
   [na: empty array → GLT-E0213] [reference: Pine v6 array.first · MQL5 a[0]]
fn array.last(a: array<T>) -> T
   [na: empty array → GLT-E0213] [reference: Pine v6 array.last · MQL5 a[ArraySize(a) - 1]]
fn array.fill(a: array<T>, v: T, from: int = 0, to: int = na) -> void
   [na: [from, to) outside [0, size] → GLT-E0213] [reference: Pine v6 array.fill · MQL5 ArrayFill]
```

`remove(i)` shifts the following elements up by one place (order is preserved); `pop` takes the last element; `array.shift`/`unshift` do not exist (use `remove(0)`, `insert(0, v)`).

### 7.3 Slice, concatenate, search

```
fn array.slice(a: array<T>, from: int, to: int) -> array<T>
   [na: unless 0 ≤ from ≤ to ≤ size → GLT-E0213] [reference: Pine v6 array.slice (a view) · MQL5 ArrayCopy]
fn array.concat(a: array<T>, b: array<T>) -> array<T>
   [na: total size > 100,000 → GLT-E0217] [reference: Pine v6 array.concat (appends to a) · MQL5 ArrayCopy]
fn array.contains(a: array<T>, v: T) -> bool                where T: Eq
   [reference: Pine v6 array.includes · MQL5 (loop)]
fn array.index_of(a: array<T>, v: T) -> int?                where T: Eq
   [na: not found → na] [reference: Pine v6 array.indexof (gives -1) · MQL5 ArrayBsearch (sorted)]
```

- `slice` returns a **new array** (shallow copy), **not** a view as in Pine; `concat` returns a new array and does **not** modify `a` (unlike Pine). `compat.pine` adds an assignment step automatically to preserve the old meaning.
- `contains`, `index_of` compare with `==` (type `Eq`); a `float` element that is `na` never equals anything (including `na`).

### 7.4 Sorting

```
fn array.sort(a: array<T>, order: string = "asc") -> void   where T: Ord
   [na: na elements go last for both asc and desc; order other than "asc" | "desc" → GLT-E0211]
   [reference: Pine v6 array.sort(order.ascending) · MQL5 ArraySort]
fn array.sort_by(a: array<T>, key: fn(T) -> K, order: string = "asc") -> void   where K: Ord
   [na: na keys go last] [reference: Pine v6 (none) · MQL5 (none)]
fn array.reverse(a: array<T>) -> void
   [reference: Pine v6 array.reverse · MQL5 ArrayReverse]
```

- **Stable sort** (merge sort): two equal elements keep their original order, so `sort_by` is deterministic. Complexity O(n log n), cost counted toward the step limit.
- `float`: `na` sorts last; the order uses ordinary `<` (every `float` other than `na` is finite, so the order is total). `string` compares by code point.
- There is no `sort_indices`; use `sort_by` on an array of pairs or an array of indexes.

```glot
let zones = array<Zone>()
zones.sort_by(|z| z.top, "desc")          // highest zone first, stable
```

### 7.5 Statistics

These accept `array<T>` where `T` is `int`, `float<U>`, `money`, `qty`, `duration` (the `Num` group, §10.6), and some functions also accept `float<px>`. Summation and accumulation are **in increasing index order, with a single accumulator, rounding in `float` at each step, no compensated (Kahan) summation, no grouping, no parallelism**, so two implementations agree bit for bit.

```
fn array.sum(a: array<T>) -> T                where T: Num (excluding px)
   [na: skips na; empty → 0; int overflow → GLT-E0218; px → GLT-E0801]
   [reference: Pine v6 array.sum · MQL5 (loop)]
fn array.avg(a: array<T>) -> T?               where T: Num | float<px>
   [na: skips na; no elements left → na] [reference: Pine v6 array.avg · MQL5 MathMean]
fn array.min(a: array<T>) -> T?               where T: Ord
   [na: skips na; empty → na] [reference: Pine v6 array.min · MQL5 ArrayMinimum]
fn array.max(a: array<T>) -> T?               where T: Ord
   [na: skips na; empty → na] [reference: Pine v6 array.max · MQL5 ArrayMaximum]
fn array.median(a: array<T>) -> T?            where T: Num | float<px>
   [na: skips na; empty → na] [reference: Pine v6 array.median · MQL5 MathMedian]
fn array.variance(a: array<float<U>>, biased: bool = true) -> float?
   [na: skips na; number of elements n < 1 (biased) or n < 2 → na] [reference: Pine v6 array.variance · MQL5 MathVariance]
fn array.stdev(a: array<T>, biased: bool = true) -> D?   where T: float<U> | int; D: dist if U is px, otherwise U
   [na: as variance] [reference: Pine v6 array.stdev · MQL5 MathStandardDeviation]
fn array.percentile(a: array<T>, p: float, method: string = "linear") -> T?   where T: Num | float<px>
   [na: skips na; empty → na; p outside [0, 100] → GLT-E0211; method other than "linear" | "nearest_rank" → GLT-E0211]
   [reference: Pine v6 array.percentile_linear_interpolation / array.percentile_nearest_rank · MQL5 MathQuantile]
```

**Formulas (n is the number of non-`na` elements, `s` is the array sorted ascending, indexes from 0):**

- `avg = sum / n`.
- `median`: for odd `n` take `s[(n-1)/2]`; for even `n` take `(s[n/2 - 1] + s[n/2]) / 2` (add first, divide after).
- `variance`: two passes: `m = sum/n`, then `Σ (x - m)^2` summed in index order, divided by `n` (`biased = true`, population, same as Pine) or `n - 1`. A squared unit cannot be represented, so the result is a plain unitless `float` (the label is dropped and does not count as a label escape). `stdev = sqrt(variance)` keeps the measurement label (`dist` for `px`, `U` for `U`). `variance` returns a unitless `float` (decision 1.36).
- `percentile` with `method = "linear"`: `rank = p / 100 * (n - 1)`, `lo = floor(rank)`, `hi = min(lo + 1, n - 1)`, `f = rank - lo`, result `s[lo] + (s[hi] - s[lo]) * f`. With `method = "nearest_rank"`: `k = max(ceil(p / 100 * n), 1)`, result `s[k - 1]`.
- With `T = money`, `qty`, `duration`: `avg`, `median`, `percentile` round the result to the smallest unit with `nearest` (qty: `down`); `sum` is exact (integers).
- `px` arrays: `avg`, `median`, `percentile`, `min`, `max` give `px` (each is a linear operation, consistent with `ta.sma`); `sum` is an error (`GLT-E0801`) because a sum of prices that is not divided back is forbidden (decision 1.73). A sum of prices has no meaning; averages do (decision 1.36).

```glot
let closes = array.from(4100.0, 4102.5, 4098.0)      // unitless float in this example
let mid    = closes.median()                          // 4100.0
let p90    = closes.percentile(90)                    // 4101.5 (linear interpolation)
```

### 7.6 Higher-order functions

```
fn array.map(a: array<T>, f: fn(T) -> U) -> array<U>
   [na: a result over 100,000 elements cannot happen because it has the same size as a] [reference: Pine v6 (for loop) · MQL5 (loop)]
fn array.filter(a: array<T>, f: fn(T) -> bool) -> array<T>
   [reference: Pine v6 (for loop) · MQL5 (loop)]
fn array.reduce(a: array<T>, init: U, f: fn(U, T) -> U) -> U
   [reference: Pine v6 (for loop) · MQL5 (loop)]
```

- A lambda is written `|x| expression`, `|acc, x| expression` or `|x| { ... }` (the body is an `expr` or a `block`; grammar rule `lambda`). A lambda with no arguments is written `|| { ... }`. Iteration is in increasing index order; `reduce` starts with `init`, result `f(f(init, a[0]), a[1])...`. `reduce` on an empty array returns `init`.
- The cost of each lambda call counts toward the step limit (spec §13).

```glot
let ups   = closes.filter(|c| c > 4100.0)
let total = closes.reduce(0.0, |acc, c| acc + c)
let pct   = closes.map(|c| (c - 4100.0) / 4100.0)
```

### 7.7 Binary search

```
fn array.binary_search(a: array<T>, v: T) -> int           where T: Ord
   [na: a must be sorted ascending with no na (not checked in release builds, checked in `glot test`)]
   [reference: Pine v6 array.binary_search · MQL5 ArrayBsearch]
fn array.lower_bound(a: array<T>, v: T) -> int             where T: Ord
fn array.upper_bound(a: array<T>, v: T) -> int             where T: Ord
   [reference: Pine v6 array.binary_search_leftmost / binary_search_rightmost · MQL5 ArrayBsearch]
```

- `binary_search`: returns the index of the **leftmost matching element**; if none, returns `-(insertion point) - 1` (negative, as in Java), that is `-1 - lower_bound`.
- `lower_bound`: the first index with `a[i] >= v` (`size` if none). `upper_bound`: the first index with `a[i] > v`. To insert while keeping order, use `insert(lower_bound(a, v), v)`.

Function count for §7: §7.1 (6) + §7.2 (10) + §7.3 (4) + §7.4 (3) + §7.5 (8) + §7.6 (3) + §7.7 (3).

---
