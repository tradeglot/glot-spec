# Export tables: 1. Language features to Pine v6, MQL5, MQL4

Part of [export.md](../export.md) (index, levels and workflow). Spec section numbers refer to `../../glot-spec-1.0.md`.

## 1. Language features

### 1.1 Program kinds and headers

| Glot | Pine v6 | Level | MQL5 | Level | MQL4 | Level |
| --- | --- | --- | --- | --- | --- | --- |
| `indicator` (§3) | `indicator()` | exact | indicator with `OnCalculate`, buffers per `plot` | exact | same as MQL5 (`IndicatorBuffers`) | exact |
| `strategy` (§3) | `strategy()` | exact (with `fill = pine`) | EA: body runs once per closed bar of the chart timeframe inside `OnTick` (new-bar check) | exact (with `fill = mt5`); approx with `fill = pine` | same as MQL5 | exact / approx |
| `expert` with only `on_bar(chart tf)` and `on_init` | `strategy()` body | approx (one event per bar; `on_init` becomes `var` initialization) | EA | exact | EA | exact |
| `expert` with `on_tick`, `on_timer`, `on_trade`, several `on_bar` | none (`GLT-X0201`) | | EA: `OnTick`, `OnTimer`, `OnTradeTransaction`, `OnInit`, `OnDeinit`; event priority (decision 1.45) kept by a dispatcher in `GlotRuntime.mqh` | exact | `OnTick`, `OnTimer`; `on_trade` emulated by diffing orders each tick | approx |
| `library` (§11) | `library()` with `export` functions | exact | `.mqh` include | exact | `.mqh` include | exact |
| `overlay`, `timeframe`, `calc_on = tick` | `overlay`, `timeframe` (indicator) or input note, `calc_on_every_tick = true` | exact | `#property indicator_chart_window`; tick mode = body in every `OnTick` | exact | same | exact |
| `account = hedging` | none for strategy (`GLT-X0202`): Pine strategies are netting only | | hedging account required; the EA checks `ACCOUNT_MARGIN_MODE` in `OnInit` and refuses to run on netting | exact | MQL4 is always hedging | exact |
| `account = netting` | default | exact | netting account required (checked in `OnInit`) | exact | emulated: an opposite order closes first | approx |
| `glot 1.0` version line | `//@version=6` | exact | comment in header | exact | comment in header | exact |

### 1.2 Types and values

| Glot | Pine v6 | Level | MQL5 | Level | MQL4 | Level |
| --- | --- | --- | --- | --- | --- | --- |
| `int` (64-bit, overflow is an error) | `int` (overflow not checked) | approx (`GLT-W1301` only if the compiler cannot prove no overflow) | `long`; overflow check in `GlotRuntime.mqh` | helper | `long` + check | helper |
| `int / int` yields `float` | `/` already yields float | exact | `(double)a / b` | exact | same | exact |
| `float`, `bool`, `string` | `float`, `bool`, `string` | exact | `double`, `bool`, `string` | exact | same | exact |
| `price`, `money`, `qty` (fixed point) | `float`; order prices pass through `math.round_to_mintick` | approx (money to the cent not guaranteed) | `double`; `NormalizeDouble(x, _Digits)` at the order boundary; volume rounded to `SYMBOL_VOLUME_STEP` | approx | same | approx |
| Unit labels (§4.4) | erased, kept as comments | exact (no runtime effect) | erased, comments | exact | erased | exact |
| `time` (UTC ms) | `time` (UTC ms) | exact | `datetime` (seconds, broker server time) plus a `GmtOffset` input | approx (DST handled only if the user sets the offset rule) | same | approx |
| `duration`, `timeframe`, `color` (`#RRGGBBAA`) | int ms, `timeframe.*` strings, `color.new(c, transp)` with `transp = 100 - round(AA * 100 / 255)` | exact | `long`, `ENUM_TIMEFRAMES`, `color` (alpha dropped; transparency only on objects that support it) | approx for alpha | same | approx |
| `symbol` (`TG:FX:XAUUSD`) | `syminfo.tickerid` for the running symbol; other symbols become a string `input` the user fills in (`"OANDA:XAUUSD"`) | approx | running symbol `_Symbol`; others become string inputs (broker names) | approx | same | approx |
| `series<T>`, `x[n]` | native series | exact (`GLT-W1302` when a literal `n` ≥ 4,000, decision 1.116) | ring buffer per series in `GlotRuntime.mqh`, depth from the compiler's history analysis | helper | same | helper |
| `history(x, max = N)` | `max_bars_back(x, N)` | exact (`GLT-W1302` when `N` ≥ 4,000, decision 1.116) | ring buffer of N | helper | same | helper |
| `na`, `x is na`, `x ?? y` | `na`, `na(x)`, `nz(x, y)` | exact | `EMPTY_VALUE` for buffers, `NaN` (`GlotNa`) elsewhere; `GlotIsNa`, `GlotNz` | helper | same | helper |
| `T?` optional for non-series values | `na` | exact | `struct` with a `has` flag | helper | same | helper |
| `struct`, `enum` | `type`, `enum` | exact | `struct`, `enum` | exact | same | exact |
| `class` with fields and methods | `type` + `method` functions | exact | `class` | exact | `class` | exact |
| `interface` with one implementation in the program | devirtualized | exact | `interface` or devirtualized | exact | abstract class | exact |
| `interface` with several implementations, dynamic dispatch | none (`GLT-X0101`): Pine has no dynamic dispatch | | `interface` | exact | abstract base class | exact |
| Generics `fn f<T: Ord>` | monomorphized per used type | exact | `template<typename T>` | exact | template | exact |
| Lambdas `\|x\| ...` | inlined when called at a known site; otherwise none (`GLT-X0102`) | exact / none | inlined; otherwise a functor class | exact | same | exact |
| Recursion | none (`GLT-X0103`): Pine forbids recursive calls; the exporter does not rewrite to loops | | native | exact | native | exact |
| `array<T>`, `map<K,V>`, `matrix<T>` | `array`, `map`, `matrix` | exact (Pine `map` keeps insertion order, checked in conformance, decision 2.31; a mismatch switches the export to the helper) | dynamic arrays, `map` through the `GlotRuntime.mqh` helper that keeps insertion order (not `CHashMap`), `matrix` | helper (decision 1.69) | dynamic arrays; map in `GlotRuntime.mqh`; matrix in helper | helper |
| Anonymous struct literal | named `type` generated | exact | named `struct` | exact | same | exact |
| `const`, `let`, `let mut`, `var` (§5) | value, `=`, `var` | exact | `const`, local, `static`/global | exact | same | exact |
| `varip` (intrabar state, if used) | `varip` | exact | global updated per tick | exact | same | exact |

### 1.3 Control flow and functions

| Glot | Pine v6 | Level | MQL5 / MQL4 | Level |
| --- | --- | --- | --- | --- |
| `if`, `match`, `?:` | `if`, `switch`, `?:` | exact | `if`, `switch`/`if` chains, `?:` | exact |
| `for i in a..b`, `a..=b` | `for i = a to b - 1` with a guard for empty ranges (`b <= a` skips) | exact | `for (int i = a; i < b; i++)` | exact |
| `for x in array` | `for x in arr` | exact | index loop | exact |
| `while` | `while` | exact (Pine loop time limit applies, `GLT-W1302`) | `while` | exact |
| Stateful call in a branch (forbidden in Glot, `GLT-E0201`) | does not occur; `@conditional_state` code exports to the plain Pine call in the branch | exact | state object per call site; `@conditional_state` updates only when the branch runs | helper |
| Stateful functions (§7.1), one state per call site | Pine already keeps one state per call site | exact | one state object per call site generated by the exporter | helper |
| `each s in universe` (§9.7), indicators only | one `request.security` per symbol, unrolled; at most the Pine request limit (40, to verify) | approx (`align = fill_forward` only; other `align` values are none `GLT-X0204`) | loop over symbols with per-symbol state arrays; `CopyRates` per symbol | exact with `align = fill_forward` or `skip`; approx with `na` |
| `each` with `trade.*` on a symbol other than the chart symbol | none (`GLT-X0203`): Pine strategies trade the chart symbol only | | native multi-symbol EA | exact |
| `count(s in universe where ...)`, `all`, `any`, `forall`, `implies` | expanded expressions | exact | loops | exact |
| Imports `import "author/lib" @1.2` | inlined if the library license allows redistribution; otherwise none (`GLT-X0401`) | exact / none | inlined into the `.mq5` or a separate `.mqh` | exact / none |
| `use compat.pine` | maps back to the original Pine call (the round trip of the converter) | exact | through the MQL tables | approx |
| `use compat.mql5`, `use compat.mql4` | through the Pine tables | approx | maps back to the original MQL call | exact |

### 1.4 Data, orders and safety

| Glot | Pine v6 | Level | MQL5 | Level | MQL4 | Level |
| --- | --- | --- | --- | --- | --- | --- |
| `open high low close volume time hl2 hlc3 ohlc4 bar_index` | same names | exact | arrays via `CopyRates`/`OnCalculate`, series order handled by the helper | exact | same | exact |
| `data.series(sym, tf, lookahead = off)` | `request.security(sym, tf, expr[1], lookahead = barmerge.lookahead_on)` (the standard non-repainting form) | exact | `iBarShift` on the last closed higher-timeframe bar, `CopyRates` | exact (needs the history loaded, `GLT-W1303`) | `iBarShift`, `iClose`... | exact |
| `data.series(..., lookahead = on)` (indicators only) | `lookahead_on` without shift | exact | current unclosed bar | exact | same | exact |
| `trade.buy/sell(type = market)` | `strategy.entry` (plus `strategy.close` first when reversing with `compat.pine` semantics) | exact | `CTrade.Buy/Sell` | exact | `OrderSend(OP_BUY/OP_SELL)` | exact |
| `type = limit/stop` | `strategy.order(..., limit/stop)` | exact | `CTrade.BuyLimit`... | exact | `OP_BUYLIMIT`... | exact |
| `size = risk_pct(x)` | qty computed in the script from `strategy.equity`, SL distance and `syminfo.pointvalue` | approx (Pine sizes at signal time, not at fill; difference listed) | lots from `AccountInfoDouble(ACCOUNT_EQUITY)`, `SYMBOL_TRADE_TICK_VALUE`, `SYMBOL_TRADE_TICK_SIZE`, rounded to the volume step | exact | same with `MarketInfo` | exact |
| `size = equity_pct(x)` | `default_qty_type = strategy.percent_of_equity` or computed qty | exact | computed from equity and contract size | exact | same | exact |
| `size = lots(x)` | `qty` in contracts (lots × `syminfo.pointvalue` conversion, to verify per market) | approx | lots | exact | lots | exact |
| `sl/tp = dist.*` from the real fill price | `strategy.exit(loss/profit in ticks)` (Pine measures from the entry fill) | exact | SL/TP set after fill from `PositionGetDouble(POSITION_PRICE_OPEN)` in `OnTradeTransaction` | exact | modify after `OrderSend` returns | exact |
| `sl = level(x)`, `toward_safety` rounding | `strategy.exit(stop = x)` with rounding in the helper | exact | `NormalizeDouble` with directional rounding helper | helper | same | helper |
| `max_slippage` | none in Pine backtests; dropped with `GLT-W1301` | approx | `CTrade.SetDeviationInPoints` | exact | `slippage` argument of `OrderSend` | exact |
| `trade.modify`, `close(fraction)`, `close_all`, `cancel` | `strategy.exit` update, `strategy.close(qty_percent)`, `strategy.close_all`, `strategy.cancel` | exact | `PositionModify`, `PositionClosePartial`, loop close, `OrderDelete` | exact | `OrderModify`, `OrderClose(lots)`, `OrderDelete` | exact |
| `reason` | `comment` (Pine) | exact | order comment (truncated to 31 characters, `GLT-W1304`) | approx | same | approx |
| `position.*`, `account.*`, `orders` | `strategy.position_size`, `strategy.position_avg_price`, `strategy.openprofit`, `strategy.equity` | exact | `PositionGet*`, `AccountInfo*`, `OrdersTotal` filtered by magic number | exact | `OrderSelect` loop by magic number | exact |
| `risk { ... }` (§9.5) | `strategy.risk.max_intraday_loss`, `max_position_size`, `max_cons_loss_days`; others as guards before each `strategy.entry` | approx (not enforced by a risk gate) | guard function `GlotRiskAllows()` before every entry; exits always allowed (decision 1.44) | approx (not enforced by a risk gate) | same | approx |
| `fill = pine` / `fill = mt5`, `process_on_close` | Pine fills itself; `process_orders_on_close` | exact for `pine`; approx for `mt5` | MT5 fills itself; a `fill = pine` strategy keeps MT5 market fills (no next-bar-open emulation in the EA) and the report lists the difference (decision 1.68) | exact for `mt5`; approx for `pine` | same as MQL5 | exact for `mt5`; approx for `pine` |
| `session(..., tz)` | `time(timeframe.period, "0900-1500", "Asia/Ho_Chi_Minh")` | exact | session check in broker time using the `GmtOffset` input | approx | same | approx |
| `alert(...)` | `alert()` / `alertcondition()` | exact | `Alert()`, `SendNotification()` | exact | same | exact |
| Drawing (`plot`, `plotshape`, `hline`, `fill`, `bgcolor`, `label`, `line`, `box`, `table`) | native, same limits (500 per kind) | exact | buffers (`DRAW_LINE`, `DRAW_ARROW`, `DRAW_FILLING`, `DRAW_COLOR_*`), objects (`OBJ_TEXT`, `OBJ_TREND`, `OBJ_RECTANGLE`); `table` with `OBJ_LABEL` grid | approx (styling) | same | approx |
| ML `ml.load`, `model.predict` (§10) | none (`GLT-X0301`): Pine cannot run models | | `OnnxCreateFromBuffer` with the model embedded as a resource, `OnnxRun` | approx (MT5 inference is not bit-identical to the Glot ONNX core) | none (`GLT-X0301`) | |
| `math.random(seed)` | `math.random(seed = ...)` | approx (different sequence, `GLT-W1301`) | xorshift in the helper, same sequence as Glot | helper | same | helper |
| `test` blocks, `fixture`, `expect` | not exported in 1.0 (listed; decision 1.70) | | not exported (listed) | | not exported | |
| `log.*` | `log.info` | exact | `Print` | exact | `Print` | exact |
