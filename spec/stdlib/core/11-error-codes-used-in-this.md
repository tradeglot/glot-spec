# Glot 1.0 Core Library: Types, Operators and Utilities: 11. Error codes used in this file

Part of [core.md](../core.md) (index, conventions and contents).

## 11. Error codes used in this file

Codes already in `README.md`: `GLT-E0210` to `GLT-E0218`; in the spec: `GLT-E0201`, `GLT-E0202`, `GLT-E0801`, `GLT-E0802`, `GLT-E0803`. The codes `GLT-E0217` and `GLT-E0218` are defined here and recorded in the table of `README.md` §3. `GLT-E0219` and `GLT-E0225` are defined in §10.2, `GLT-E0224` in §10.4. The library-wide error registry: [error-codes.md](../error-codes.md).

| Code | Meaning | Suggested fix |
| --- | --- | --- |
| `GLT-E0217` | Collection or string size limit exceeded (array, `map`, `matrix` over 100,000 elements; string over 1,000,000 code points) | Reduce the size, remove old elements, compute over a sliding window |
| `GLT-E0218` | 64-bit integer overflow, or a `float` to `int` conversion outside the range | Use `float`, reduce the magnitude, check the domain before computing |
| `GLT-E0219` | Reference cycle between `class` instances (where detectable at compile time) | Use `weak<T>` for the back-reference |
| `GLT-E0224` | A `class` does not implement an `interface` it names: missing method, or a signature that differs (§10.4) | Add the method with exactly the interface's parameter and return types |
| `GLT-E0225` | Misplaced `self` (not the first parameter, or outside a `class` or `interface` body), or a name used twice in one class (method and field, or two methods) (§10.2) | Move `self` first, or rename one of the members |

`GLT-E0211` is used for: a run-time parameter out of its domain (`clamp` with `lo > hi`, `digits` out of range, unknown time zone, invalid regex pattern, nonexistent date, modifying a structure while iterating, mixed currencies where unknown at compile time, a history index above `max`).

---
