# Export tables: 2. Stdlib to Pine v6

Part of [export.md](../export.md) (index, levels and workflow). This table is the reverse of [compatibility/01-pine-v6-v5-to-glot.md](../compatibility/01-pine-v6-v5-to-glot.md); where that table maps a Pine name to a Glot name, the exporter maps it back, so only the rules and the exceptions are listed here.

## 2. Stdlib to Pine v6

### 2.1 General rules

| Rule | What the exporter does |
| --- | --- |
| Reverse of the converter table | Every Glot function that the converter produces from a Pine built-in with level `native` maps back to that built-in (`ta.sma` → `ta.sma`, `ta.crossover` → `ta.crossover`, `str.format` → `str.format`) |
| `style = pine` (default) | Pine built-in, level `exact` |
| `style = mt5` | Pine has no MT5 seeding; the exporter inlines a `glot_rt_*` function with the MT5 formula, level `helper` |
| Rule R (`na` mid-series keeps the previous value, `ta.md` §0.4) | Pine re-seeds after `na`. When the compiler proves the input has no mid-series `na` (plain OHLC, or a chain of `na`-free functions), the Pine built-in is used (`exact`); otherwise a `glot_rt_*` version that applies rule R is inlined (`helper`) |
| Unit-label escapes (`x.raw`, `as_px`, `as_dist`) | Removed; no runtime effect |
| Glot-only names | Inlined as Pine functions prefixed `glot_rt_`, each with a comment pointing to the Glot spec section |
| Pine limits | The report checks the script against known Pine limits (request calls, plot count 64, loop time, `max_bars_back`, compile size) and warns `GLT-W1302`; for history depth the warning fires when a literal index `x[n]` or a `history(x, max = N)` cap is at least 4,000, 80% of Pine's 5,000-bar limit per series (decision 1.116); values to verify against the current TradingView documentation |

### 2.2 Exceptions and Glot-only functions

| Glot | Pine v6 output | Level | Note |
| --- | --- | --- | --- |
| `ta.ema/rma/dema/tema(..., style = pine)` | `ta.ema`, `ta.rma`, nested `ta.ema` | exact | rule R applies (§2.1) |
| `ta.atr(len, style = mt5)` | `glot_rt_atr_sma(len)` (SMA of true range, as MT5 `iATR`) | helper | |
| `ta.supertrend` | `ta.supertrend` with the sign of `dir` flipped (`dir * -1`) | exact | Pine uses −1 for up |
| `ta.rsi`, `ta.cci`, `ta.mfi`, `ta.wpr`, `ta.stoch`, `ta.macd`, `ta.bb`, `ta.kc`, `ta.dmi`, `ta.sar`, `ta.vwap`, `ta.pivothigh/low`, `ta.highest/lowest(bars)`, `ta.valuewhen`, `ta.barssince`, `ta.cum`, `ta.change`, `ta.mom`, `ta.roc`, `ta.stdev`, `ta.variance`, `ta.correlation`, `ta.linreg`, `ta.percentrank`, `ta.alma`, `ta.hma`, `ta.vwma`, `ta.swma`, `ta.wma`, `ta.cmo`, `ta.cog`, `ta.tsi`, `ta.obv`, `ta.accdist`, `ta.pvt`, `ta.nvi`, `ta.pvi`, `ta.wad`, `ta.wvad`, `ta.iii`, `ta.tr`, `ta.range`, `ta.median`, `ta.mode`, `ta.percentile_*`, `ta.rising`, `ta.falling`, `ta.cross*` | the Pine built-in of the same name, struct results unpacked from Pine tuples (`[m, s, h] = ta.macd(...)`) | exact | |
| `ta.highestbars`, `ta.lowestbars` | `ta.highestbars`, `ta.lowestbars` (Pine returns a negative offset; the exporter negates it) | exact | |
| `ta.ichimoku`, `ta.alligator`, `ta.gator`, `ta.fractals`, `ta.ao`, `ta.ac`, `ta.bwmfi`, `ta.bears`, `ta.bulls`, `ta.demarker`, `ta.force`, `ta.osma`, `ta.rvi`, `ta.envelopes`, `ta.trix`, `ta.chaikin`, `ta.cmf`, `ta.chop`, `ta.ulcer`, `ta.kama`, `ta.frama`, `ta.vidya`, `ta.t3`, `ta.zlema`, `ta.natr`, `ta.stochrsi`, `ta.stdev_ma`, `ta.bbw`, `ta.kcw`, `ta.dc`, `ta.aroon`, `ta.adx`, `ta.zigzag`, `ta.pivots`, `ta.heikin_ashi`, `ta.volumes`, `ta.linreg_slope`, `ta.max_all`, `ta.min_all`, `ta.fixnan` | built-in where Pine has one with the same formula (`ta.bbw`, `ta.kcw`, `ta.cmo`, `fixnan`, `ta.max`, `ta.min`...), otherwise an inlined `glot_rt_*` function with the Glot formula | exact / helper | which ones have a Pine built-in with the same formula: to verify per function in conformance |
| `ta.heikin_ashi` used as bars for other `ta.*` | `request.security(ticker.heikinashi(syminfo.tickerid), ...)` | approx | non-standard bars repaint (`GLT-W0205` in the other direction) |
| `math.*` | `math.*` (Pine has the same core set); `math.random` approx | exact | |
| `str.*`, `array.*`, `map.*`, `matrix.*` | same-named Pine namespaces; methods with dot syntax | exact | negative array index: Pine v6 supports it, Glot `get_or` becomes a guarded `array.get` |
| `time.*` with an explicit `tz` | `hour(time, tz)`, `dayofweek(time, tz)` with ISO conversion (Glot Monday = 1 ... Sunday = 7; Pine Sunday = 1) | exact | |
| `color.up`, `color.down`, `color.accent` (theme tokens) | concrete colors from the TradeGlot palette: up blue, down orange | exact | colors are written as literals so they keep the brand rule |
| `color.text`, `color.background` | `chart.fg_color`, `chart.bg_color` | exact | both follow the viewer's theme |
| `input.*` | `input.int`, `input.float`, `input.bool`, `input.string`, `input.session`, `input.timeframe`, `input.symbol`, `input.source` | exact | `minval`, `maxval`, `step`, `group`, `tooltip` kept |
| `dist.pips(n)` | `n * glot_rt_pip()` where the pip follows decision 1.48 from `syminfo.mintick` and `syminfo.type` | approx | Pine has no broker pip definition |
| `dist.atr(len, mult)` at order time | `ta.atr(len) * mult` computed on the signal bar | approx | Glot measures ATR at the order time; for `calc_on = close` they are the same bar |
| `alert(msg)` | `alert(msg, alert.freq_once_per_bar_close)` | exact | |
| `data.tick(s)`, `on_tick` data (`t.bid`, `t.ask`) | none (`GLT-X0205`) | none | Pine has no bid and ask |
| `symbol_info().*` | `syminfo.*` where present (`mintick`, `pointvalue`, `currency`, `type`, `timezone`); others none (`GLT-X0206`) | exact / none | |
