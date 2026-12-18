# Glot 0.3 Core Library: Types, Operators and Utilities: 10. `struct`, `class`, `enum`, `interface`, generics

Part of [core.md](../core.md) (index, conventions and contents).

## 10. `struct`, `class`, `enum`, `interface`, generics

### 10.1 `struct`: value

```glot
struct Zone { top: float, bottom: float, born: time }
let z = Zone { top: 4120.0, bottom: 4100.0, born: time }
```

- **Copied by value.** Assignment, passing to a function, putting into an `array`/`map`, and returning are all **copies**; changing the copy does not affect the original. An implementation may use copy-on-write but the meaning must be that of copy-by-value. A field that is another `struct` is deep-copied by value; a field that is a `class` or `array`/`map` copies the **reference** (both copies point to the same object).
- **Modifying fields** only through a variable declared `mut`, `var` or `varip`: `mut z = ...; z.top = 4130.0`. A `let` variable is immutable. A field may have a default value (`field = "=" expr`).
- **Comparison `==`, `!=`**: available automatically when every field has `Eq`: each field is compared in declaration order with that field's `==`; a `float` field that is `na` makes the result `false` (even against itself). `<`, `>` do not exist (unless you write `impl Ord` with a `class`; a `struct` holds data only).
- **Display:** `"{z}"` gives `Zone { top: 4120, bottom: 4100, born: 2026-12-02T07:00:00Z }`.
- There are no methods on `struct`; use free functions or turn it into a `class`.
- **Anonymous struct.** `{name: value, ...}` where the values have different types is an unnamed struct with an **inferred** type (`{len: int, sess: Session}`); read fields with `.name`, copied by value, compared with `==` field by field like an ordinary `struct`. There is no `any` or `record` type: wherever several types must be accepted, the library states the concrete type (for example `map<string, InputValue>` in `run`, `ml-and-testing.md` §4.2). A type name cannot be written for an anonymous struct; declare a `struct` if a name is needed.

### 10.2 `class`: reference counted

```glot
class Breakout impl Signal {
    level: float
    fn score(self) -> float { (close - self.level) / ta.atr(14) }
}
let b = Breakout { level: 4110.0 }
```

- **Passed by counted reference** (reference counting): assignment, passing, and putting into an array share **the same object**; a change through any reference is visible through every reference. An object is reclaimed when no references remain.
- **Reference cycles.** There is no cycle collector (decision 1.34). A reference cycle between `class` instances is a **compile-time error `GLT-E0219` where detectable**. For a back-reference (for example a child pointing to its parent) use `weak<T>`: a non-owning reference that does not keep the object alive and does not count toward the reference count. Cycles that the compiler cannot detect statically are not reclaimed during the run (memory remains capped per plan, spec §13).
- `weak<T>`: `weak(x)` creates a weak reference to a `class` instance `x`; `w.get() -> T?` returns the object, or `na` if it has already been reclaimed. A `weak<T>` field does not take part in cycle detection.
- A `class` field can be modified through any variable (including `let`); `let` only forbids reassigning the name.
- **Comparison `==`** is **identity comparison** (the same object), not field comparison. For value comparison write `impl Eq` or use a comparison function.
- **Copying:** `x.clone()` is a shallow copy (a new object, value fields copied by value, reference fields kept as they are); `x.deep_clone()` is a deep copy (nested classes, arrays and maps are copied too). Both are built-in on every `class`; `deep_clone` on a graph with cycles is error `GLT-E0211`.
- A `class` only `impl`s `interface`s and has no inheritance (spec §4.5). There is no `null`: use `T?`.
- The order of reclamation and the moment a destructor would run are not observable from code (there are no destructors), so they do not affect determinism.

**Methods (decision 1.67).**

- A `fn` declared in a `class` body whose **first** parameter is `self` is a **method**, called as `x.name(args)`; `self` has the class type and its fields are read and changed only through `self.field` (no implicit field names). A `fn` in a class body without `self` is an **associated function**, called as `ClassName.name(args)` (for example a constructor helper `Breakout.at(level)`).
- `self` anywhere but the first parameter of a `fn` in a `class` or `interface` body: `GLT-E0225`. A method and a field, or two `fn`s, with the same name in one class: `GLT-E0225` (there is no overloading). The built-in `clone` and `deep_clone` (above) cannot be redefined.
- A method may change fields through `self` (a class is a reference, §10.2), and the change is visible through every reference.
- **Stateful methods.** A method that is stateful (spec §7.1) keeps its state per **call site**, as a free function does; the state does not belong to the object. The call site follows `GLT-E0201` (top level, every bar). Through an interface, one call site keeps a separate state for each concrete class that it reaches.
- Generic classes: `class Box<T> { ... }` methods may use `T`; each concrete type is monomorphized (§10.5).

```glot
class Level impl Signal {
    price: float
    hits: int = 0
    fn at(price: float) -> Level { Level { price: price } }
    fn score(self) -> float { (close - self.price) / self.price }
    fn touch(self) { self.hits += 1 }
}
let lv = Level.at(4110.0)
if high >= lv.price and low <= lv.price { lv.touch() }
```

### 10.3 `enum`

```glot
enum Trend { up, down, flat }
```

No attached data. Values are written `Trend.up`. Built-in functions:

```
fn Trend.to_string(x: Trend) -> string                 // x.to_string()
   [reference: Pine v6 str.tostring(enum) · MQL5 EnumToString]
fn Trend.from_string(s: string) -> Trend?
   [na: matches no name (case-sensitive) → na] [reference: Pine v6 (none) · MQL5 (EnumToString loop)]
fn Trend.values() -> array<Trend>                      // in declaration order
fn Trend.ordinal(x: Trend) -> int                      // x.ordinal(), from 0
fn Trend.count() -> int
```

- `to_string` returns the declared name exactly: `Trend.up.to_string() == "up"`. `"{x}"` gives the same result.
- Ordering (`<`, `>`, `min`, `max`) follows `ordinal` (declaration order); `Eq` and `Ord` are built in.
- Can be used as a `map` key. There is no default value; for a missing value use `Trend?`.
- `match` must cover all values or have `_` (the compiler warns about a missing branch).

### 10.4 `interface`

```glot
interface Signal { fn score(self) -> float }
```

- Only declares function signatures. `class X impl Signal` must implement all of them; a missing one is a compile error (`GLT-E0224`).
- **Conformance (decision 1.67).** A class method implements an interface method when the name is the same, both take `self`, and the other parameter types and the return type are **exactly** equal (units included; no variance). Parameter names and default values may differ; a call through the interface uses the interface's defaults. A missing method or a signature that differs: `GLT-E0224`. A generic interface is implemented for concrete types: `class X impl Source<float>`. When a class implements two interfaces with the same method name, one method must satisfy both signatures, else `GLT-E0224`. Only methods with `self` can appear in an interface.
- A variable of type `Signal` holds any `class` object that implements `Signal`; calls go through a virtual table, deterministically (not dependent on memory addresses). When the concrete type is known at compile time the call is direct. A `struct` cannot implement an interface (it has no methods).
- **Built-in interfaces:** `Eq` (`fn eq(self, other: Self) -> bool`), `Ord` (`fn cmp(self, other: Self) -> int`, returns `-1`, `0`, `1`; `Ord` implies `Eq`), `Num` (§10.6), `Display` (`fn to_string(self) -> string`). A `class` can `impl Eq`/`Ord`/`Display` itself to be used with `sort`, `contains`, interpolation.
- `==` on a `class` is still identity; `array.contains` and `array.index_of` use `Eq.eq` if the `class` has `impl Eq`, otherwise identity.

### 10.5 Generics

```glot
fn clamp<T: Ord>(x: T, lo: T, hi: T) -> T { math.min(math.max(x, lo), hi) }
fn mean<T: Num>(a: array<T>) -> T? { a.avg() }
struct Pair<A, B> { first: A, second: B }
```

- Type parameters have constraints `T: Ord`, `T: Eq`, `T: Num` or a combination `T: Ord + Num` (grammar rule `generic_param`). Calling with a type that does not satisfy the constraints is a compile error.
- **Monomorphization:** each concrete set of types generates its own copy of the code; the unit label check (§1.2) is done on each concrete copy, so `Num` with `float<px>` is still `GLT-E0801` if the function adds two `px`.
- Type parameters are inferred from the arguments; when there are no arguments to infer from, write them explicitly: `array.new<float>(0)`.
- There is no specialization by type; there are no user-defined constraints other than `interface`.

### 10.6 Built-in constraints

| Constraint | Types that satisfy it | Allows |
| --- | --- | --- |
| `Eq` | `int`, `float<U>`, `bool`, `string`, `time`, `duration`, `price`, `money`, `qty`, `color`, `symbol`, `timeframe`, `enum`, `struct` (when every field is `Eq`), `class` with `impl Eq`, `T?` with `T: Eq` | `==`, `!=`, `array.contains`, `index_of`, `map` keys (only the key group in §8) |
| `Ord` | `int`, `float<U>`, `string`, `time`, `duration`, `price`, `money`, `qty`, `enum`, `class` with `impl Ord` | `< > <= >=`, `min`, `max`, `clamp`, `sort`, `binary_search`, `percentile` |
| `Num` | `int`, `float<U>` (any label), `money`, `qty`, `duration` | `+`, `-`, multiplication/division by a unitless number, `sum`, `avg`, `median`, the zero constant (`T.zero`) |

`bool`, `color`, `symbol`, `timeframe`, `struct` have no `Ord`. `price` has `Ord` and `Eq` but not `Num` (because `price + price` is forbidden); `avg` and `median` of a `price` array go through `float<px>` with `.to_float()`.

---
