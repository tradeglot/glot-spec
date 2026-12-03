# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.2: 4. MQL4 to Glot

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 4. MQL4 to Glot

MQL4 runs on MetaTrader 4 (one account, a per-order model similar to hedging). A program becomes an `expert`. The parts shared with MQL5 (strings, math, arrays, output) are the same as §3.8 and are not repeated.

### 4.1 Lifecycle

| MQL4 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `int init()`, `int OnInit()` | `on_init { ... }` | | `native` |
| `int deinit()`, `void OnDeinit(const int reason)` | `on_deinit { ... }` | | `native` |
| `int start()`, `void OnTick()` | `on_tick(t)` or `on_bar(tf)` (§5) | `start()` is called every tick; see example 5 in `conversion-examples.md` | `native` |
| `OnTimer`, `EventSetTimer` | `on_timer(every = ...)` | | `native` |
| `OnChartEvent` | None | | `none` (`GLT-C0301`) |
| `OnTester` | None | | `none` (`GLT-C0401`) |
| `IsConnected()`, `IsTradeAllowed()`, `IsExpertEnabled()`, `IsStopped()`, `IsDllsAllowed()`, `IsLibrariesAllowed()`, `IsTradeContextBusy()` | Dropped | Connection and permission management belongs to the runtime | `native` |
| `IsTesting()`, `IsOptimization()`, `IsVisualMode()`, `IsDemo()` | `account.mode` (`backtest`, `paper`, `live`) | Code that behaves differently between testing and live is flagged with `GLT-W0804` | `compat` |

### 4.2 Orders

| MQL4 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `OrderSend(symbol, cmd, volume, price, slippage, stoploss, takeprofit, comment, magic, expiration, arrow_color)` | `trade.buy(...)` / `trade.sell(...)` per `cmd` | `OP_BUY`, `OP_SELL`: market orders; `OP_BUYLIMIT`, `OP_SELLLIMIT`, `OP_BUYSTOP`, `OP_SELLSTOP`: `type = limit \| stop`, `price`. `volume` becomes `lots(volume)` or, recommended, `risk_pct`. `slippage` (points) becomes `max_slippage = dist.points(n)`. `stoploss`, `takeprofit` are prices: `level(...)`; `0` means unset, the parameter is dropped. `comment` becomes `reason`; `magic`: dropped; `expiration` becomes `expiry = until(t)`; `arrow_color` dropped | `native` |
| `OrderModify(ticket, price, stoploss, takeprofit, expiration, arrow_color)` | `trade.modify(id, price, sl, tp)` | `ticket` becomes `id`; the converter keeps a mapping table from the `ticket` variable to `id` | `native` |
| `OrderClose(ticket, lots, price, slippage, arrow_color)` | `trade.close(id, fraction = as_pct(lots / size))` | | `native` |
| `OrderCloseBy(ticket, opposite, arrow_color)` | None | Closing by an opposite order (hedging) | `none` (`GLT-C0312`) |
| `OrderDelete(ticket, arrow_color)` | `trade.cancel(id)` | | `native` |
| `OrderSelect(index, SELECT_BY_POS, MODE_TRADES)` | Iterate the program's `positions` and `orders` | `MODE_TRADES` includes open orders and pending orders | `native` |
| `OrderSelect(ticket, SELECT_BY_TICKET)` | Access by `id` | | `native/compat` |
| `OrderSelect(i, SELECT_BY_POS, MODE_HISTORY)` | `trades.closed[i]` | | `native/compat` |
| `OrdersTotal()` | `positions.size() + orders.count()` | MQL4 also counts pending orders. The "check there are no orders" pattern (§5) | `native` |
| `OrdersHistoryTotal()` | `trades.closed.size()` | | `native` |
| `OrderTicket()`, `OrderType()`, `OrderLots()`, `OrderOpenPrice()`, `OrderClosePrice()`, `OrderStopLoss()`, `OrderTakeProfit()`, `OrderProfit()`, `OrderSwap()`, `OrderCommission()`, `OrderOpenTime()`, `OrderCloseTime()`, `OrderSymbol()`, `OrderComment()`, `OrderExpiration()` | Fields of `Position` (`positions[i]`) or `ClosedTrade` (`trades.closed[i]`): `id`, `side`, `size`, `avg_price` (or `entry_price`), `exit_price`, `sl`, `tp`, `pnl`, `swap`, `commission`, `open_time` (or `entry_time`), `exit_time`, `symbol`, `reason`; a pending order's `expiry` is at `orders[i].expiry` | MQL4 `OrderProfit` excludes swap/fees; Glot `pnl` is after costs (verify in conformance, decision 2.30) | `native` |
| `OrderMagicNumber()` | Dropped (§5) | | `native` |
| `OrderPrint()` | `log.info(...)` | | `native` |
| `GetLastError()`, `ERR_*` | `OrderResult.reason.code` / `on_trade(ev)` with `rejected` | MQL4 error codes map partially to the `GLT-R*` reason codes (code registry in `error-codes.md`) | `compat` |
| `ResetLastError()`, `ErrorDescription` | Dropped | | `native` |
| `RefreshRates()` | Dropped | Data is always fresh | `native` |
| `OrderSend` in a retry loop with `Sleep` | Drop the loop; the runtime handles rejections | The "retry" pattern (§5) | `native/none` (`GLT-C0306`) |

### 4.3 Prices and symbol information

| MQL4 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `Ask`, `Bid` (variables) | `t.ask`, `t.bid` in `on_tick(t)` | Outside `on_tick`: `data.tick().ask`, `data.tick().bid` | `native/compat` |
| `Point` | `dist.points(1)` | | `native` |
| `Digits` | `symbol_info().digits` | | `native` |
| `Symbol()` | `symbol` | | `native` |
| `Period()` | `timeframe` | | `native` |
| `MarketInfo(sym, MODE_LOW)`, `MODE_HIGH` | `low`, `high` of the daily bar or `data.series(sym, D1)` (high/low of the day: verify in conformance, decision 2.30) | | `native/compat` |
| `MarketInfo(sym, MODE_TIME)`, `MODE_BID`, `MODE_ASK`, `MODE_POINT`, `MODE_DIGITS`, `MODE_SPREAD` | `time`, `bid`, `ask`, `point`, `digits`, `spread` of `symbol_info`/`t` | | `native` |
| `MarketInfo(sym, MODE_STOPLEVEL)`, `MODE_FREEZELEVEL` | Dropped (runtime) | | `native` |
| `MarketInfo(sym, MODE_LOTSIZE)`, `MODE_TICKVALUE`, `MODE_TICKSIZE`, `MODE_MINLOT`, `MODE_LOTSTEP`, `MODE_MAXLOT` | `.contract_size`, `.tick_value`, `.tick_size`, `.min_qty`, `.qty_step`, `.max_qty` | | `native` |
| `MarketInfo(sym, MODE_SWAPLONG)`, `MODE_SWAPSHORT`, `MODE_SWAPTYPE` | `.swap_long`, `.swap_short`; `SWAPTYPE` to verify per venue (decision 2.23) | | `native/compat` |
| `MarketInfo(sym, MODE_MARGINREQUIRED)`, `MODE_MARGININIT` | `symbol_info().margin_long`, `.margin_short` (read-only; decision 1.14); the risk gate also checks margin (`GLT-R1015`) | | `native` |
| `MarketInfo(sym, MODE_MARGINMAINTENANCE)`, `MODE_MARGINHEDGED`, `MODE_MARGINCALCMODE`, `MODE_PROFITCALCMODE` | None (`GLT-C0101`); margin is checked by the risk gate (`GLT-R1015`) | | `none` |
| `MarketInfo(sym, MODE_TRADEALLOWED)`, `MODE_STARTING`, `MODE_EXPIRATION` | `.trade_mode`; `STARTING`/`EXPIRATION` (futures contracts): none | | `native/none` |
| `AccountBalance()`, `AccountEquity()`, `AccountFreeMargin()`, `AccountMargin()`, `AccountProfit()`, `AccountCredit()`, `AccountLeverage()`, `AccountCurrency()`, `AccountName()`, `AccountNumber()`, `AccountServer()`, `AccountCompany()`, `AccountStopoutLevel()`, `AccountFreeMarginCheck(...)`, `AccountFreeMarginMode()` | `account.balance`, `.equity`, `.margin_free`, `.margin_used`, `.credit`, `.stop_out_level`, `.leverage`, `.currency`, `account.equity - account.balance` (for `AccountProfit`); `Name`, `Number`, `Server`, `Company`: not provided (privacy) | `AccountFreeMarginCheck` does not exist; margin is checked by the risk gate (`GLT-R1015`); margin fields are read-only (decision 1.14) | `native/none` |
| `NormalizeDouble(x, Digits)` | Dropped | | `native` |

### 4.4 Bar series and indicators

| MQL4 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `High[i]`, `Low[i]`, `Open[i]`, `Close[i]`, `Time[i]`, `Volume[i]` | `high[i]`, `low[i]`, `open[i]`, `close[i]`, `time[i]`, `volume[i]` | MQL4 arrays are `AsSeries` by default (`[0]` is newest) like Glot, so indexes stay the same. `Close[0]` is the current unclosed price: in `on_bar` it becomes `close[0]` (the bar that just closed) and changes meaning; the converter changes `[i]` to `[i + 1]` when moving from "every tick" to "every closed bar" (recorded in the report) | `native` |
| `Bars` | `bar_index + 1` | | `native` |
| `iOpen`, `iHigh`, `iLow`, `iClose`, `iTime`, `iVolume (sym, tf, shift)` | `data.series(sym, tf)` and `[shift]`; for the same symbol/timeframe use the built-in series | MQL4 `iClose(sym, H4, 0)` reads the unclosed H4 bar: Glot `lookahead = off` does not return it, so the value changes (report) | `native` |
| `iBars(sym, tf)` | `compat.mql5.iBars` (counts the loaded bars of `data.series(sym, tf)`) | | `compat` |
| `iBarShift(sym, tf, time, exact)` | `compat.mql5.iBarShift` (as in §3.3) | | `compat` |
| `iHighest(sym, tf, type, count, start)`, `iLowest(...)` | `ta.highestbars`, `ta.lowestbars` (flip sign/offset) | `High[iHighest(NULL, PERIOD_H1, ...)]` takes an index from this timeframe to read an array of another timeframe: a hidden bug in the original (example 5); Glot always uses the right timeframe | `native` |
| `iMA(sym, tf, period, ma_shift, ma_method, applied_price, shift)` | `ta.ma(src, period, method, style = mt5)[shift]` with `method` per `ma_method` (`sma`, `ema`, `smma`, `lwma`) | MQL4 style: returns the value directly at `shift`. `MODE_SMA`, `MODE_EMA`, `MODE_SMMA`, `MODE_LWMA`. `ma_shift` is added to the backward index (sign: verify in conformance, decision 2.27) | `native` |
| `iRSI(sym, tf, period, applied_price, shift)` | `ta.rsi(src, period)[shift]` | | `native` |
| `iMACD(sym, tf, fast, slow, signal, applied_price, mode, shift)` | `ta.macd(...)` and select the component `MODE_MAIN`/`MODE_SIGNAL`, `[shift]` | | `native` |
| `iBands(sym, tf, period, deviation, bands_shift, applied_price, mode, shift)` | `ta.bb(...)`; `MODE_MAIN`, `MODE_UPPER`, `MODE_LOWER` | `bands_shift` sign: verify in conformance, decision 2.27 | `native` |
| `iStochastic(sym, tf, Kperiod, Dperiod, slowing, method, price_field, mode, shift)` | As MQL5; `MODE_MAIN`, `MODE_SIGNAL` | | `native` |
| `iATR(sym, tf, period, shift)` | `ta.atr(period, style = mt5)[shift]` | As MQL5 (§3.2; decision 2.25) | `native` |
| `iCCI`, `iADX (mode MODE_MAIN / MODE_PLUSDI / MODE_MINUSDI)`, `iSAR`, `iMomentum`, `iWPR`, `iOBV`, `iMFI`, `iStdDev`, `iAlligator`, `iFractals`, `iIchimoku`, `iEnvelopes`, `iAC`, `iAO`, `iBearsPower`, `iBullsPower`, `iForce`, `iDeMarker`, `iRVI`, `iOsMA`, `iBWMFI`, `iGator`, `iAD`, `iMAOnArray`, `iBandsOnArray`... | As the corresponding MQL5 ones (§3.2) | MQL4 `iMomentum` is a ratio times 100; `iOsMA` is `macd - signal`; `iMAOnArray` is `ta.*` applied to a series built from the array (warm-up: verify in conformance, decision 2.26) | `native/compat` |
| `iCustom(sym, tf, "name", ..., mode, shift)` | Replace with the Glot indicator if source is available | `.ex4` with no source | `none` (`GLT-C0304`) |
| Constants `PERIOD_M1`, `M5`, `M15`, `M30`, `H1`, `H4`, `D1`, `W1`, `MN1`, `0` (current timeframe) | `M1`...`MN1`, `timeframe` | | `native` |
| `Hour()`, `Minute()`, `Seconds()`, `Day()`, `Month()`, `Year()`, `DayOfWeek()`, `DayOfYear()` | `time.hour(time, tz)`... | Broker server time. An explicit `tz` must be chosen (recommended `session("...", tz = "UTC")`). `DayOfWeek()`: 0 is Sunday (to verify) | `native` |
| `TimeHour(t)`, `TimeMinute(t)`, `TimeSeconds(t)`, `TimeDay(t)`, `TimeMonth(t)`, `TimeYear(t)`, `TimeDayOfWeek(t)`, `TimeDayOfYear(t)` | `time.hour(t, tz)`... | | `native` |
| `TimeCurrent()`, `CurTime()`, `TimeLocal()`, `LocalTime()` | `timenow` (see §3.8); `TimeLocal`: none | | `native/none` (`GLT-C0306`) |
| `StrToTime`, `TimeToStr`, `StrToInteger`, `StrToDouble`, `DoubleToStr`, `StringFormat` | `time.parse`, `str.format`, `str.to_number` | | `native/compat` |
| `Print`, `Comment`, `Alert`, `PlaySound`, `SendMail`, `SendNotification`, `Sleep`, `GlobalVariable*`, `File*`, `WebRequest`, `#import`, `ObjectCreate` and the `Object*` family, `Chart*` | As §3.8 | MQL4 has `WebRequest` from build 600+ (verify in conformance, decision 2.30) | as §3.8 |
| `extern int X = 5;` | `input X = 5` | | `native` |
| `#property strict`, `#property show_inputs`, `#property copyright` | Dropped or metadata | | `native` |
| Magic number `Magic` and order filtering | Dropped (§5) | | `native` |
| Slippage `Slippage = 3` (points; on a 5-digit broker, 30 points is 3 pips) | `max_slippage = dist.points(n)` | Code often multiplies `Point * 10` for 5-digit brokers; the `pip` pattern (§5) | `native` |

---
