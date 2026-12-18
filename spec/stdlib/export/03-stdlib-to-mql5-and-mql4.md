# Export tables: 3. Stdlib to MQL5 and MQL4

Part of [export.md](../export.md) (index, levels and workflow). This table is the reverse of [compatibility/03-mql5-to-glot.md](../compatibility/03-mql5-to-glot.md) and [compatibility/04-mql4-to-glot.md](../compatibility/04-mql4-to-glot.md).

## 3. Stdlib to MQL5 and MQL4

### 3.1 General rules

| Rule | What the exporter does |
| --- | --- |
| Default style `faithful` | `ta.*` are computed by `GlotRuntime.mqh` with the Glot formulas and accumulation order, so values match the Glot run within the reference accuracy (`helper`). The file is generated per export and contains only the functions used |
| Style `idiomatic` | Uses MT5 indicator handles (`iMA`, `iRSI`, `iATR`, `iBands`, `iMACD`, `iStochastic`, `iCCI`, `iADX`, `iSAR`, `iIchimoku`...) and `CopyBuffer` where MT5 has them; level becomes `approx` where the formula differs (EMA seeding, `iATR` is an SMA of true range, `iADX` differs from Wilder's ADX; see the converter table for each) |
| Series order | All helper buffers are `AsSeries` (index 0 = newest), matching Glot `x[0]`; `OnCalculate` arrays are set with `ArraySetAsSeries` |
| Warm-up | Glot `na` during warm-up becomes `EMPTY_VALUE` in indicator buffers and `PLOT_DRAW_BEGIN` is set from the `[warmup]` entry |
| Bars | The `strategy` body runs once per closed bar (new-bar check on `iTime(_Symbol, PERIOD_CURRENT, 0)`), so `close` means the last closed bar as in Glot `calc_on = close` |
| Magic number | Each export gets a fixed `input long InpMagic`; all position and order queries filter by it, so the EA never touches positions of other EAs (matches `GLT-C0312`) |
| Symbols | Every `TG:...` symbol becomes a `string` input with the broker's symbol name; the export report lists them with the catalog name |
| Time | One `input int InpGmtOffsetHours` (and an option for automatic DST by the US or EU rule); every `tz` conversion goes through it |
| MQL4 dialect | Same back end; differences: `OrderSend`/`OrderSelect` instead of `CTrade` and positions, `MarketInfo` instead of `SymbolInfo*`, built-in `iMA(...)` returns values directly (no handles), no `OnTradeTransaction`, no ONNX, no `matrix`/`vector`, no netting mode |

### 3.2 Function groups

| Glot | MQL5 (`faithful`) | Level | MQL5 (`idiomatic`) | MQL4 | Level (MQL4) |
| --- | --- | --- | --- | --- | --- |
| `ta.sma/wma/ema/rma/dema/tema/hma/alma/vwma/kama/t3/zlema/frama/vidya` | `GlotSma`, `GlotEma`... in the helper | helper | `iMA` (SMA, EMA, SMMA, LWMA), `iDEMA`, `iTEMA`, `iFrAMA`, `iVIDyA`, `iAMA` | helper functions | helper |
| `ta.rsi`, `ta.stoch`, `ta.cci`, `ta.mfi`, `ta.wpr`, `ta.macd`, `ta.osma`, `ta.mom`, `ta.roc`, `ta.trix`, `ta.rvi`, `ta.demarker`, `ta.force`, `ta.bears`, `ta.bulls`, `ta.ao`, `ta.ac`, `ta.bwmfi`, `ta.alligator`, `ta.gator`, `ta.fractals`, `ta.ichimoku` | helper | helper | `iRSI`, `iStochastic`, `iCCI`, `iMFI`, `iWPR`, `iMACD`, `iOsMA`, `iMomentum`, ... | helper | helper |
| `ta.atr`, `ta.tr`, `ta.natr`, `ta.bb`, `ta.kc`, `ta.dc`, `ta.envelopes`, `ta.stdev`, `ta.sar`, `ta.adx`, `ta.dmi`, `ta.supertrend` | helper | helper | `iATR` (SMA of TR, approx vs `style = pine`), `iBands`, `iEnvelopes`, `iStdDev`, `iSAR`, `iADXWilder` | helper | helper |
| `ta.obv`, `ta.accdist`, `ta.cmf`, `ta.chaikin`, `ta.vwap`, `ta.volumes`, `ta.pvt`, `ta.nvi`, `ta.pvi` | helper with `tick_volume` or real `volume` as the Glot source says | helper | `iOBV`, `iAD`, `iChaikin`, `iVolumes` | helper | helper |
| `ta.highest/lowest`, `ta.highestbars/lowestbars`, `ta.crossover/under`, `ta.valuewhen`, `ta.barssince`, `ta.pivothigh/low`, `ta.zigzag`, statistics (`correlation`, `linreg`, `percentrank`, `median`, `mode`, `percentile_*`) | helper (`iHighest`/`iLowest` give the same index but are bar-shift based) | helper | `iHighest`, `iLowest` where possible | helper | helper |
| `math.*` | `Math*` / `MathRound` with Glot's half-away-from-zero rule in the helper | exact / helper | | same | exact / helper |
| `str.*` | `StringFormat`, `StringFind`, `StringSubstr`, helper for the rest | exact | | same | exact |
| `array<T>`, `map`, `matrix` | dynamic arrays, helper map in `GlotRuntime.mqh` that keeps insertion order (`CHashMap` does not promise an order; decision 1.69), `matrix`/`vector` | helper | | arrays, helper map, helper matrix | helper |
| `input.*` | `input` / `sinput` with `group` comments; enums for option lists | exact | | `extern`/`input` | exact |
| `trade.*` | `CTrade` (`Trade/Trade.mqh`) with magic number and deviation | exact | | `OrderSend`, `OrderModify`, `OrderClose`, `OrderDelete` | exact |
| `position(s).*`, `account.*`, `orders` | `PositionSelectByTicket`, `PositionGet*`, `AccountInfo*`, `OrderGet*` | exact | | `OrderSelect` loop, `AccountEquity()` | exact |
| `risk { ... }` | `GlotRiskAllows()` guard: daily loss from deals history since the day start in `tz`, open positions by magic, spread from `SYMBOL_SPREAD`, trading hours | approx (not a risk gate) | | same with `OrdersHistoryTotal` | approx |
| `on_trade(ev)` kinds | `OnTradeTransaction` mapped to `filled`, `partial`, `closed`, `modified`, `cancelled`, `stopped_out`, `tp_hit` by deal reason (`DEAL_REASON_SL`, `DEAL_REASON_TP`) | exact | | emulated per tick by diffing the order list | approx |
| `on_timer(every)` | `EventSetMillisecondTimer` | exact (timer resolution of the terminal) | | `EventSetMillisecondTimer` | exact |
| `alert`, `log.*` | `Alert`, `SendNotification`, `Print` | exact | | same | exact |
| `ml.load`, `predict` | ONNX model as `#resource`, `OnnxCreateFromBuffer`, `OnnxSetInputShape`, `OnnxRun` | approx (not bit-identical) | | none (`GLT-X0301`) | none |
| `draw.*` / `plot*` | buffers and chart objects (see §1.4) | approx (styling) | | same | approx |
| `color.up`, `color.down` | blue and orange literals from the TradeGlot palette | exact | | same | exact |
| `color.text`, `color.background` | `(color)ChartGetInteger(0, CHART_COLOR_FOREGROUND)`, `(color)ChartGetInteger(0, CHART_COLOR_BACKGROUND)` | exact | read from the chart the program runs on | same | exact |
