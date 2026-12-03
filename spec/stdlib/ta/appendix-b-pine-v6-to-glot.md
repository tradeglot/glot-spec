# Module `ta`: technical indicators: Appendix B: Pine v6 to Glot

Part of [ta.md](../ta.md) (index, conventions and contents).

## Appendix B. Pine v6 to Glot

Differences in names or conventions when converting from Pine (`compat.pine` handles them automatically):

| Pine v6 | Glot | Difference |
| --- | --- | --- |
| `ta.alma`, `ta.atr`, `ta.barssince`, `ta.cci`, `ta.change`, `ta.cmo`, `ta.cog`, `ta.correlation`, `ta.cum`, `ta.dev`, `ta.ema`, `ta.falling`, `ta.highest`, `ta.hma`, `ta.kcw`, `ta.linreg`, `ta.lowest`, `ta.median`, `ta.mfi`, `ta.mode`, `ta.mom`, `ta.percentrank`, `ta.range`, `ta.rising`, `ta.rma`, `ta.roc`, `ta.rsi`, `ta.sar`, `ta.sma`, `ta.stdev`, `ta.swma`, `ta.tr`, `ta.tsi`, `ta.valuewhen`, `ta.variance`, `ta.vwma`, `ta.wma`, `ta.wpr` | same name | Signatures change type by unit (§0.3) |
| `ta.bb(src, len, mult)` → `[basis, upper, lower]` | `ta.bb(...)` → `Bands` | Returns a struct with named fields, same order |
| `ta.bbw` | `ta.bbw` | Same |
| `ta.kc` → `[basis, upper, lower]` | `ta.kc` → `Bands` | Same; adds `range_method` |
| `ta.macd` → `[macd, signal, hist]` | `ta.macd` → `Macd{line, signal, hist}` | `macd` becomes `line` |
| `ta.dmi` → `[plus, minus, adx]` | `ta.dmi` → `Dmi` | Same |
| `ta.stoch(src, high, low, len)` | `ta.stoch` | Same (fast %K) |
| `ta.supertrend` → `[line, dir]` | `ta.supertrend` → `Supertrend` | **`dir` sign is opposite**: Pine `−1` up / `+1` down; Glot `+1` up / `−1` down |
| `ta.vwap(src, anchor, mult)` → `[vwap, upper, lower]` | `ta.vwap` → `Bands` | `vwap` becomes `basis` |
| `ta.highestbars`, `ta.lowestbars` | same name | **Opposite sign**: Pine returns `≤ 0`; Glot returns `≥ 0` |
| `ta.pivothigh`, `ta.pivotlow` | same name | Same; see the notes on confirmation lag and equal values |
| `ta.pivot_point_levels` → array | `ta.pivots` → `Pivots` | Struct with named fields |
| `ta.cross`, `ta.crossover`, `ta.crossunder` | same name | Same as the operators `crosses`, `crosses_over`, `crosses_under` |
| `ta.max`, `ta.min` | `ta.max_all`, `ta.min_all` | Renamed |
| `ta.percentile_linear_interpolation`, `ta.percentile_nearest_rank` | same name | Same |
| `ta.accdist`, `ta.iii`, `ta.nvi`, `ta.obv`, `ta.pvi`, `ta.pvt`, `ta.wad`, `ta.wvad` (variables) | `ta.accdist()`, ... (parameterless functions) | Become functions because they have `bars`/`start` parameters |
| `ta.tr` (variable) and `ta.tr(handle_na)` | `ta.tr(handle_na)` | The Pine variable corresponds to `handle_na = false` |
| `math.sum` | `ta.sum` | Module change |
| `fixnan` | `ta.fixnan` | Module change |
| `ticker.heikinashi` | `ta.heikin_ashi` | Function returns `Bars` |
| `timeframe.change(tf)` | `time.change(tf, tz)` (`core.md` §5.6) | By timeframe. For calendar and session periods (day, week, month, session) use `time.change(D1 / W1 / MN1, tz)` and `session.is_first_bar(s)` as anchors for `ta.vwap` and `ta.pivots` (decision 1.9) |
| `nz(x, y)` | `x ?? y` | Language operator |
