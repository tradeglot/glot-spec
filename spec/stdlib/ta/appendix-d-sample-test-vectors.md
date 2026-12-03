# Module `ta`: technical indicators: Appendix D: Sample test vectors

Part of [ta.md](../ta.md) (index, conventions and contents).

## Appendix D. Sample test vectors

Each vector can be computed by hand and serves as a starter conformance test for any implementation. `—` is `na`. Tolerance per README §2.6.

**D1. `sma`, `wma`, `ema`, `rma`, `swma`** with `src = [1, 2, 3, 4, 5, 6]`, `len = 3` (`swma` has no `len`):

| Function | Result by bar 0..5 |
| --- | --- |
| `ta.sma(src, 3)` | —, —, 2, 3, 4, 5 |
| `ta.wma(src, 3)` | —, —, 2.333333333, 3.333333333, 4.333333333, 5.333333333 |
| `ta.ema(src, 3)` (pine, `a = 0.5`) | —, —, 2, 3, 4, 5 |
| `ta.ema(src, 3, style = mt5)` | 1, 1.5, 2.25, 3.125, 4.0625, 5.03125 |
| `ta.rma(src, 3)` | —, —, 2, 2.666666667, 3.444444444, 4.296296296 |
| `ta.swma(src)` | —, —, —, 2.5, 3.5, 4.5 |

**D2. `rsi`** with `src = [10, 11, 12, 11, 12, 13]`, `len = 3`: changes `+1, +1, −1, +1, +1`.

| Bar | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| `ta.rsi(src, 3)` | — | — | — | 66.666667 | 77.777778 | 85.185185 |

(`au` = 2/3, 7/9, 23/27; `ad` = 1/3, 2/9, 4/27.)

**D3. `crossover`:** `a = [1, 2, 3, 4]`, `b = [3, 3, 3, 3]`: `ta.crossover(a, b)` = `false, false, false, true`; `ta.crossunder(b, a)` = `false, false, false, true`.

**D4. `barssince` and `valuewhen`:** `cond = [F, F, T, F, F, T, F]`, `src = [10, 20, 30, 40, 50, 60, 70]`.

| Function | Result |
| --- | --- |
| `ta.barssince(cond)` | —, —, 0, 1, 2, 0, 1 |
| `ta.valuewhen(cond, src, 0)` | —, —, 30, 30, 30, 60, 60 |
| `ta.valuewhen(cond, src, 1)` | —, —, —, —, —, 30, 30 |

**D5. `pivothigh`:** `high = [1, 2, 5, 3, 2, 6, 4, 3]`, `left = 2`, `right = 2`: `ta.pivothigh(high, 2, 2)` = —, —, —, —, 5, —, —, 6. The value 5 belongs to bar 2 and appears at bar 4; the value 6 belongs to bar 5 and appears at bar 7.

**D6. `highestbars` on ties:** `src = [3, 5, 5, 2]`, `len = 3`, bar 3: the window of bars 1..3 = `5, 5, 2`; `ta.highestbars(src, 3)` = 1 (bar 2, closest to the current bar).

**D7. `stdev`, `variance`:** `src = [1, 2, 3]`, `len = 3`, bar 2: `ta.stdev(src, 3)` = 0.816496581 (`sqrt(2/3)`); `ta.variance(src, 3)` = 0.666666667; `ta.variance(src, 3, biased = false)` = 1.

**D8. `median`:** `ta.median([3, 1, 2], 3)` = 2; `ta.median([1, 2, 3, 4], 4)` = 2.5.

**D9. `percentile`:** window `[15, 20, 35, 40, 50]`, `len = 5`, `p = 40`: `percentile_nearest_rank` = 20; `percentile_linear_interpolation` = 29.

**D10. `heikin_ashi`:** bar 0 `O=10 H=12 L=9 C=11`; bar 1 `O=11 H=13 L=10 C=12.5`.

| | `ha_open` | `ha_high` | `ha_low` | `ha_close` |
| --- | --- | --- | --- | --- |
| Bar 0 | 10.5 | 12 | 9 | 10.5 |
| Bar 1 | 10.5 | 13 | 10 | 11.625 |

**D11. `zigzag`:** `high = low = [100, 105, 111, 104, 99, 108, 115]`, `deviation = 10%`. Confirmations: bar 2 → low 100 (`pivot_bar` 0); bar 4 → high 111 (`pivot_bar` 2); bar 6 → low 99 (`pivot_bar` 4). The other bars have `pivot = na`.

**D12. `mfi`, `cci` degenerate cases:** if `src` is flat across the whole window then `ta.cci` = `na` (zero deviation), `ta.mfi` = `na` (`P = N = 0`).
