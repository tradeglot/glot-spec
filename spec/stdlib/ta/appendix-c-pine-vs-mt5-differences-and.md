# Module `ta`: technical indicators: Appendix C: Pine vs MT5 differences and what Glot chooses

Part of [ta.md](../ta.md) (index, conventions and contents).

## Appendix C. Pine vs MT5 differences and what Glot chooses

| Indicator | Pine, TA-Lib | MT5 | What `style = mt5` does | Glot default |
| --- | --- | --- | --- | --- |
| EMA (and DEMA, TEMA, MACD, Bears/Bulls, TRIX, Chaikin, Force) | Seeded with the SMA of the first `len` bars | Seeded with the first price | Seeds with the first price; no warm-up | `pine` |
| RMA, SMMA | SMA seed | SMA seed | (not needed) | one way |
| RSI on flat price | 100 | 50 | Returns 50 when both averages are 0 | `pine` |
| ATR | Wilder (RMA of TR) | **SMA of TR** | SMA of TR dropping the first bar | `pine` |
| ADX, +DI, −DI | Wilder (`iADXWilder`) | **EMA** (`iADX`) | Smoothing with EMA | `pine` |
| MACD signal line | EMA | **SMA** | SMA | `pine` |
| Stochastic %K smoothing (slowing) | SMA of fast %K | **Sum of numerators over sum of denominators** | Sum over sum | `pine` |
| Momentum | Difference (`ta.mom`) | **Quotient × 100** | `ta.roc + 100` | difference |
| Bollinger standard deviation | Population | Population | (not needed) | one way |
| Parabolic SAR | Trend seeding per Pine | Slightly different seeding | (see `ta.sar`) | Pine |
| Ichimoku bars shifted | `displacement − 1` | `displacement` | Shifts by `displacement` | `pine` |
| OBV start | 0 | Adds the first bar's volume | Adds the first bar's volume | `pine` |
| Keltner | EMA of TR | (none) | (none) | EMA, choose `smma` to use ATR |
| Fractals | `pivothigh/low(2, 2)` confirmed with lag | Marked backward at the middle bar | (unchanged: marked at the confirmation bar) | one way |
| stdev around an average other than SMA | (none) | `iStdDev` | `ta.stdev_ma` | separate function |
| Default parameters of Stochastic and CCI | `ta.stochastic(14, 3, 3)`, `ta.cci(20)` | `iStochastic` 5, 3, 3; `iCCI` 14 | `compat.mql5` passes the MT5 defaults | Pine defaults (decision 1.16) |
| Mid-series `na` in recursive functions (EMA, RMA, KAMA, ...) | Pine re-seeds with an SMA after an `na` | (no `na`; uses `EMPTY_VALUE`) | (unchanged) | Hold the previous value (rule R). `compat.pine` reproduces the Pine way |
