# Glot 0.2 Core Library: Types, Operators and Utilities

Status: complete draft for review · 2026-12-02 · Accompanies `../glot-spec-0.3.md` (§4, §5, §6, §12) and `README.md` (signature notation). Open items are resolved in the [decision log](decisions.md); decisions applied here are cited as "decision 1.x".

## Table of contents

1. [Operators and type rules](core/01-operators-and-type-rules.md#1-operators-and-type-rules)
2. [`units`: units, `price`, `money`, `qty`](core/02-units-units-price-money-qty.md#2-units-units-price-money-qty)
3. [`math`](core/03-math.md#3-math)
4. [`str`](core/04-str.md#4-str)
5. [`time`](core/05-time.md#5-time)
6. [`color`](core/06-color.md#6-color)
7. [`array<T>`](core/07-array-t.md#7-arrayt)
8. [`map<K,V>`](core/08-map-k-v.md#8-mapkv)
9. [`matrix<float>`](core/09-matrix-float.md#9-matrixfloat)
10. [`struct`, `class`, `enum`, `interface`, generics](core/10-struct-class-enum-interface-generics.md#10-struct-class-enum-interface-generics)
11. [Error codes used in this file](core/11-error-codes-used-in-this.md#11-error-codes-used-in-this-file)
12. [Open items](core/12-open-items.md#12-open-items)

General conventions: numbers use the international format (`4,116.40`); functions can be called two equivalent ways, `array.push(a, x)` and `a.push(x)`; every function in this file is deterministic (spec §12); a function not marked `[stateful]` is pure and may be called inside an `if` branch.

---

## Section files

Each section lives in its own file so agents can read one part at a time.

- [1. Operators and type rules](core/01-operators-and-type-rules.md)
- [2. `units`: units, `price`, `money`, `qty`](core/02-units-units-price-money-qty.md)
- [3. `math`](core/03-math.md)
- [4. `str`](core/04-str.md)
- [5. `time`](core/05-time.md)
- [6. `color`](core/06-color.md)
- [7. `array<T>`](core/07-array-t.md)
- [8. `map<K,V>`](core/08-map-k-v.md)
- [9. `matrix<float>`](core/09-matrix-float.md)
- [10. `struct`, `class`, `enum`, `interface`, generics](core/10-struct-class-enum-interface-generics.md)
- [11. Error codes used in this file](core/11-error-codes-used-in-this.md)
- [12. Open items](core/12-open-items.md)
