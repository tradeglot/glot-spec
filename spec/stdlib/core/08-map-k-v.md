# Glot 1.0 Core Library: Types, Operators and Utilities: 8. `map<K,V>`

Part of [core.md](../core.md) (index, conventions and contents).

## 8. `map<K,V>`

A hash table that keeps insertion order.

- **Allowed keys (`K`):** `int`, `string`, `symbol`, `timeframe`, `enum`. **Not** `float` (NaN and `-0.0`), `price`, `money`, `bool`, `struct`, `class`.
- **Iteration order = insertion order.** A `set` on an existing key **keeps its position**; after `remove` and then `set` again, the key goes to the **end**. `keys()`, `values()` and `for k, v in m` follow this order (spec §12).
- **Limit:** 100,000 elements (`GLT-E0217` when exceeded).
- **Reference:** a `map` is a reference object like `array` (`let b = a` shares it, `copy()` for a shallow copy); `var` persists across bars and is restored every tick (like arrays).
- **Shorthand syntax:** `m[k]` reads (a missing key is error `GLT-E0215`); `m[k] = v` writes. The literal `{ "a": 1, "b": 2 }` creates a `map<string, int>` when all values have the same type; literal keys are `IDENT` or strings (per the grammar rule `map_lit`), and the key type `K` of a literal is always `string`. When the keys are names and the values have **different types** (`{ len: 20, sess: session("0900-1500") }`) the literal is an **anonymous struct** (§10.1, spec §4.5), not a `map`.
- **Iteration:** `for k, v in m`. Changing the structure (`set` of a new key, `remove`, `clear`) inside the loop itself is error `GLT-E0211`; `set` on an existing key is allowed.
- **Functions returning `V?` by `na`:** when `V` is `float`, `get` of a missing key gives `na` (the same `V?`).

```
fn map.new<K, V>() -> map<K, V>
   [reference: Pine v6 map.new<K, V> · MQL5 CHashMap<K, V>]
fn map.get(m: map<K, V>, k: K) -> V?
   [na: key not present → na] [reference: Pine v6 map.get · MQL5 CHashMap::TryGetValue]
fn map.get_or(m: map<K, V>, k: K, default: V) -> V
   [reference: Pine v6 (map.get + nz) · MQL5 CHashMap::TryGetValue]
fn map.set(m: map<K, V>, k: K, v: V) -> void
   [na: adding a new key when size = 100,000 → GLT-E0217] [reference: Pine v6 map.put · MQL5 CHashMap::Add / TrySetValue]
fn map.contains(m: map<K, V>, k: K) -> bool
   [reference: Pine v6 map.contains · MQL5 CHashMap::ContainsKey]
fn map.remove(m: map<K, V>, k: K) -> V?
   [na: key not present → na, no error] [reference: Pine v6 map.remove · MQL5 CHashMap::Remove]
fn map.keys(m: map<K, V>) -> array<K>
   [reference: Pine v6 map.keys · MQL5 CHashMap::CopyTo]
fn map.values(m: map<K, V>) -> array<V>
   [reference: Pine v6 map.values · MQL5 CHashMap::CopyTo]
fn map.size(m: map<K, V>) -> int
   [reference: Pine v6 map.size · MQL5 CHashMap::Count]
fn map.clear(m: map<K, V>) -> void
   [reference: Pine v6 map.clear · MQL5 CHashMap::Clear]
fn map.copy(m: map<K, V>) -> map<K, V>
   [reference: Pine v6 map.copy · MQL5 (none)]
fn map.set_all(m: map<K, V>, from: map<K, V>) -> void
   [reference: Pine v6 map.put_all · MQL5 (none)]
```

`keys()` and `values()` return a **new array** (a copy), not a view.

```glot
var last = map<string, float>()
last.set("XAUUSD", close)
let prev = last.get_or("XAUUSD", close)
mut text = ""
for k, v in last {
    text = text + "{k}: {v}\n"
}
if bar_state.is_last {
    label.new(bar_index, close, text)
}
```

`plot` cannot be called inside the loop: plot call sites must be static (`GLT-E0611`, decision 1.75); objects such as `label` and `table` can.

---
