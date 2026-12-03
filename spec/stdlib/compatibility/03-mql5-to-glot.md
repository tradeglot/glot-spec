# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.2: 3. MQL5 to Glot

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 3. MQL5 to Glot

An MQL5 program becomes an `expert` (has `OnTick`), an `indicator` (has `OnCalculate`), or a `library`. A script (`OnStart`) has no equivalent (§6).

### 3.1 Event functions and lifecycle

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `int OnInit()` | `on_init { ... }` | `INIT_SUCCEEDED`, `INIT_FAILED`, `INIT_PARAMETERS_INCORRECT`: initialization failure becomes a run-time error; the converter drops the return code. The maximum `on_init` time follows the package (§13) | `native` |
| `void OnDeinit(const int reason)` | `on_deinit(reason) { ... }` | `reason` is a string (`"user_stop"`, `"error"`, `"kill_switch"`...; `data-and-trading.md` §9.2), not a numeric `REASON_*` code: the converter maps `REASON_*` constants to the closest string | `native` |
| `void OnTick()` | `on_tick(t) { ... }`; or `on_bar(tf)` when the "new bar" pattern is recognized (§5) | Every tick vs. every closed bar; converting to `on_bar` changes the entry time from "first tick of a new bar" to "bar close" (recorded in the report) | `native` |
| `void OnTimer()` with `EventSetTimer(sec)` | `on_timer(every = 1m)` | `sec` becomes `duration` (`sec = 60` becomes `1m`); `EventSetMillisecondTimer(ms)`: below 1 second is not supported (`on_timer` minimum is 1 second; the converter rounds up to 1 second and raises `GLT-W0201`) | `native` |
| `EventKillTimer()` | None (stop with a `var` flag) | The timer is fixed for the whole session; stop handling with a `var` flag | `compat` |
| `void OnTrade()` | `on_trade(ev)` | No transaction details; use `ev.kind` | `native` |
| `void OnTradeTransaction(trans, request, result)` | `on_trade(ev)`; `ev.kind` (`filled`, `partial`, `closed`, `rejected`, `modified`, `expired`, `stopped_out`, `tp_hit`; the `TradeEvent` type is in `data-and-trading.md` §9.4) | `MqlTradeRequest`/`MqlTradeResult` are not exposed; code that reads `trans.type == TRADE_TRANSACTION_DEAL_ADD` becomes `ev.kind == filled` (to verify coverage of transaction types) | `native/compat` |
| `int OnCalculate(rates_total, prev_calculated, time[], open[], high[], low[], close[], tick_volume[], volume[], spread[])` | The `indicator` body runs every bar | The loop `for(i = prev_calculated; i < rates_total; i++)` becomes per-bar computation; array indexes convert per §5 | `native` |
| `int OnCalculate(rates_total, prev_calculated, begin, price[])` (single-price-array form) | The `indicator` body with `input src = close` (spec §8) | | `native` |
| `void OnChartEvent(id, lparam, dparam, sparam)` | None | UI events (mouse clicks, buttons, keys) | `none` (`GLT-C0301`) |
| `OnBookEvent(symbol)` | None | Depth of market | `none` (`GLT-C0309`) |
| `OnStart()` (script) | None | A one-shot program not tied to bars | `none` (`GLT-C0402`) |
| `OnTester()`, `OnTesterInit/Pass/Deinit()` | No custom objective function; optimize by report metrics (`ml-and-testing.md` §6.8) | Custom criteria cannot be converted | `none` (`GLT-C0401`) |
| `ExpertRemove()` | `risk.halt(reason)` (`data-and-trading.md` §8.5) | Blocks new orders; does not remove the program | `compat` |
| `IsStopped()` | Dropped | The VM stops itself | `native` |
| `Sleep(ms)` | None | No waiting, no system clock | `none` (`GLT-C0306`) |
| `EventChartCustom` | None | Sending events between programs | `none` (`GLT-C0311`) |

### 3.2 Indicators: `iXXX` and `CopyBuffer`

`iMA(...)` returns a handle; `CopyBuffer(handle, buffer, start, count, arr)` fetches values. The converter drops the handle, replaces `iMA` with `ta.ema` (or the corresponding function) on a series, and replaces `CopyBuffer` with index access per §5. `IndicatorRelease(handle)` is dropped. When the `symbol`/`timeframe` parameters differ from the running symbol: use `data.series(sym, tf)` then apply `ta.*` to the field.

Defaults (decision 1.16): native Glot defaults follow Pine (`ta.stochastic(14, 3, 3)`, `ta.cci(20)`); `compat.mql5` uses MT5 defaults (stochastic 5, 3, 3; CCI 14). Warm-up differences of `iRSI`, `iStochastic`, `iStdDev`, `iEnvelopes`, DEMA/TEMA, and `iMAOnArray` are verified in conformance (decision 2.26).

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `iMA(sym, tf, period, shift, method, applied)`; `MODE_SMA`, `MODE_EMA`, `MODE_SMMA`, `MODE_LWMA` | `ta.ma(src, len, method, style = mt5)` with `MaMethod` `sma`, `ema`, `smma` (`ta.rma`), `lwma` (`ta.wma`); `ta.md` Appendix A | `SMMA` is Wilder: `ta.rma`. `ma_shift` becomes a backward index `[shift]` (sign direction: verify in conformance, decision 2.27) | `native` |
| `applied`: `PRICE_CLOSE`, `PRICE_OPEN`, `PRICE_HIGH`, `PRICE_LOW`, `PRICE_MEDIAN`, `PRICE_TYPICAL`, `PRICE_WEIGHTED` | `close`, `open`, `high`, `low`, `hl2`, `hlc3`, `hlcc4` | | `native` |
| `iMACD(sym, tf, fast, slow, signal, applied)` | `ta.macd(src, fast, slow, signal, style = mt5)` | Buffer 0: MAIN becomes `.line`, 1: SIGNAL becomes `.signal`. MT5 has no histogram (Glot adds `.hist`); `iOsMA` is `ta.osma` | `native` |
| `iRSI(sym, tf, period, applied)` | `ta.rsi(src, len, style = mt5)` | Slightly different warm-up on the first bars (verify in conformance, decision 2.26) | `native` |
| `iATR(sym, tf, period)` | `ta.atr(period, style = mt5)` | MT5 uses the simple average of TR (`style = mt5`), not Wilder as in Pine's default `ta.atr` (`style = pine`) (verify in conformance, decision 2.25) | `native` |
| `iBands(sym, tf, period, shift, deviation, applied)` | `ta.bb(src, period, deviation)` | Buffer 0: `.basis`, 1: `.upper`, 2: `.lower`; `bands_shift` sign: verify in conformance, decision 2.27 | `native` |
| `iStochastic(sym, tf, Kperiod, Dperiod, slowing, method, price_field)` | `ta.stochastic(K, slowing, D, ma_method, price_field, style = mt5)` | Buffer 0: `.k`, 1: `.d`. `STO_LOWHIGH`/`STO_CLOSECLOSE` become `PriceField` `low_high`/`close_close`. `compat.mql5` uses the MT5 defaults 5, 3, 3 (decision 1.16) | `native` |
| `iCCI(sym, tf, period, applied)` | `ta.cci` | `compat.mql5` uses the MT5 default 14 (decision 1.16) | `native` |
| `iADX(sym, tf, period)`, `iADXWilder` | `ta.dmi(period, period, style = mt5)` | Buffer 0: `.adx`, 1: `.plus`, 2: `.minus`; `iADXWilder` is `style = pine` (smoothing and seed bar: verify in conformance, decision 2.1) | `native` |
| `iSAR(sym, tf, step, maximum)` | `ta.sar(step, step, maximum)` | | `native` |
| `iMomentum(sym, tf, period, applied)` | `ta.roc(src, period) + 100` | MT5 returns a ratio times 100, unlike Pine's `ta.mom` (a difference); do not use `ta.mom` (verify in conformance, decision 2.25) | `native` |
| `iWPR(sym, tf, period)` | `ta.wpr` | | `native` |
| `iOBV(sym, tf, applied_volume)` | `ta.obv(style = mt5)` | `VOLUME_TICK` becomes `volume` (the data's tick volume); `VOLUME_REAL` needs real volume data (availability depends on the source) | `native` |
| `iMFI(sym, tf, period, applied_volume)` | `ta.mfi(hlc3, period)` | As above | `native` |
| `iVolumes(sym, tf, applied_volume)` | `ta.volumes()` | | `native` |
| `iStdDev(sym, tf, period, shift, method, applied)` | `ta.stdev_ma(src, period, ma_method, style = mt5)` | | `native` |
| `iEnvelopes`, `iDEMA`, `iTEMA`, `iAMA`, `iFrAMA`, `iVIDyA`, `iTriX` | `ta.envelopes(src, period, deviation, ma_method, style = mt5)`, `ta.dema`, `ta.tema`, `ta.kama` (for `iAMA`), `ta.frama`, `ta.vidya`, `ta.trix(src, period, style = mt5)` | Names and parameters per `ta.md` Appendix A | `native` |
| `iBearsPower`, `iBullsPower`, `iForce`, `iChaikin`, `iAD`, `iRVI`, `iDeMarker`, `iBWMFI`, `iAO`, `iAC` | `ta.bears`, `ta.bulls`, `ta.force`, `ta.chaikin`, `ta.accdist` (for `iAD`), `ta.rvi`, `ta.demarker`, `ta.bwmfi`, `ta.ao`, `ta.ac` (with `style = mt5` where available; `ta.md` Appendix A) | | `native` |
| `iFractals` | `ta.fractals(2, 2)` (returns `Fractals` with `.up`, `.down`) | 5-bar fractal; returned 2 bars late | `native` |
| `iAlligator(sym, tf, jaw_period, jaw_shift, teeth_period, teeth_shift, lips_period, lips_shift, method, applied)` | `ta.alligator(src, jaw, jaw_shift, teeth, teeth_shift, lips, lips_shift)` | Buffer 0: `.jaw`, 1: `.teeth`, 2: `.lips`; a positive `shift` shifts into the future when drawing (use `offset` in `indicator` only) | `native/compat` |
| `iGator` | `ta.gator(...)` (`.upper`, `.lower`) | | `native` |
| `iIchimoku(sym, tf, tenkan, kijun, senkou_b)` | `ta.ichimoku(tenkan, kijun, senkou_b, displacement = kijun, style = mt5)` | Buffer 0: `.tenkan`, 1: `.kijun`, 2: `.cloud_a`, 3: `.cloud_b`, 4: chikou is `close[kijun]` read backward (`ta.md` Appendix A). SENKOU shifts into the future, CHIKOU into the past: use `offset` only in `indicator`; in `strategy` the code reads the correct shifted index | `native` |
| `iCustom(sym, tf, "name", ...)` | Replace with the converted Glot indicator (`import`) if source is available; otherwise not converted | An `.ex5` indicator with no source | `none` (`GLT-C0304`) |
| `CopyBuffer(handle, buffer_num, start, count, arr[])` | Take index `[start + i]` of the series (§5) | `buffer_num` selects the component as in the rows above; `AsSeries` must be known (§3.3) | `native` |
| `BarsCalculated(handle)` | Dropped | Glot has no handles | `native` |
| `IndicatorCreate(...)`, `IndicatorParameters`, `IndicatorRelease` | Dropped, or unsupported when created dynamically | | `none` (`GLT-C0101`) |

### 3.3 Bar data and arrays

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `ArraySetAsSeries(arr, true)` | Dropped; use index `[0]` as the newest bar | The "reversed array" pattern (§5) | `native` |
| `CopyRates(sym, tf, start, count, MqlRates[])` | `open[i]`, `high[i]`, `low[i]`, `close[i]`, `volume[i]`, `time[i]` | For the same symbol and timeframe use the built-in series; otherwise `data.series`. `MqlRates.spread`, `.real_volume`: `data` has spread if the source does | `native` |
| `CopyTime`, `CopyOpen`, `CopyHigh`, `CopyLow`, `CopyClose`, `CopyTickVolume`, `CopyRealVolume`, `CopySpread` | The corresponding series | | `native` |
| `CopyTicks`, `CopyTicksRange` | None; `data.tick(sym)` gives only the latest tick | Bulk historical ticks | `none` (`GLT-C0309`) |
| `iTime(sym, tf, shift)`, `iOpen`, `iHigh`, `iLow`, `iClose`, `iVolume` | `time[shift]`... for the same symbol and timeframe; otherwise `data.series(sym, tf)` then `.close[shift]` | `iClose` on a higher timeframe at an unclosed bar: `data.series` returns only closed higher-timeframe bars (`lookahead = off`), so the index-0 value differs from the original | `native` |
| `iBars(sym, tf)`, `Bars(sym, tf)` | `bar_index + 1` (same timeframe) or `compat.mql5` counts the loaded bars of `data.series(sym, tf)` (lives in `compat.mql5` only, decision 1.12) | | `native/compat` |
| `iBarShift(sym, tf, time, exact)` | `compat.mql5.iBarShift` (scans `data.series(sym, tf).time[i]` within the package's history depth; lives in `compat.mql5` only, decision 1.12) | Index of the bar that contains the time `time` | `compat` |
| `iHighest(sym, tf, type, count, start)`, `iLowest(...)` | `ta.highestbars(high, count)[start] + start` | MQL returns an index counted from the newest bar (newest bar is 0) of the window that starts at `start`; Glot's `ta.highestbars` returns the number of bars since the current bar (non-negative), so shift the window with `[start]` then add `start` | `native` |
| `SeriesInfoInteger(sym, tf, SERIES_BARS_COUNT / SERIES_FIRSTDATE / SERIES_LASTBAR_DATE / SERIES_SERVER_FIRSTDATE / SERIES_SYNCHRONIZED)` | None | Data sync state belongs to the runtime | `none` (`GLT-C0101`) |
| `ENUM_TIMEFRAMES`: `PERIOD_CURRENT`, `PERIOD_M1`, `M2`, `M3`, `M4`, `M5`, `M6`, `M10`, `M12`, `M15`, `M20`, `M30`, `H1`, `H2`, `H3`, `H4`, `H6`, `H8`, `H12`, `D1`, `W1`, `MN1` | `timeframe`, `M1`, `tf("2m")`, `M3`, `tf("4m")`, `M5`, `tf("6m")`, `tf("10m")`, `tf("12m")`, `M15`, `tf("20m")`, `M30`, `H1`, `tf("2h")`, `tf("3h")`, `H4`, `tf("6h")`, `tf("8h")`, `tf("12h")`, `D1`, `W1`, `MN1` | Timeframes without their own name use `tf("...")` (spec §2) | `native` |
| `Period()`, `_Period`, `PeriodSeconds(tf)` | `timeframe`, `timeframe.in_seconds(tf)` | | `native` |
| Plain data arrays `double a[]`, `ArrayResize`, `ArrayCopy`, `ArraySort`, `ArrayBsearch`, `ArrayMaximum`, `ArrayMinimum`, `ArrayFill`, `ArrayInitialize`, `ArrayFree`, `ArraySize`, `ArrayRange`, `ArrayIsSeries`, `ArrayIsDynamic` | `array<float>` and methods of the same meaning (`core.md`) | `ArrayMaximum` returns an index, unlike `array.max`, which returns a value: use `arr.index_of(arr.max())` (to verify) | `native` |

### 3.4 Symbol information

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `SymbolInfoDouble(sym, SYMBOL_ASK)` | `t.ask` (inside `on_tick(t)`) or `data.tick(sym).ask` | Outside `on_tick`, the current ask price is read through the runtime | `native/compat` |
| `SymbolInfoDouble(sym, SYMBOL_BID)` | `t.bid` or `data.tick(sym).bid` | | `native/compat` |
| `SymbolInfoDouble(sym, SYMBOL_POINT)` | `symbol_info(sym).point` or `dist.points(1)` | `Point` in MQL | `native` |
| `SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE)`, `SYMBOL_TRADE_TICK_VALUE` | `.tick_size`, `.tick_value` | Tick value in the account currency (`money`) | `native` |
| `SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN)`, `SYMBOL_VOLUME_MAX`, `SYMBOL_VOLUME_STEP` | `.min_qty`, `.max_qty`, `.qty_step` | The runtime rounds size to the step itself; hand-written rounding becomes redundant | `native` |
| `SymbolInfoDouble(sym, SYMBOL_TRADE_CONTRACT_SIZE)` | `.contract_size` | | `native` |
| `SymbolInfoDouble(sym, SYMBOL_SWAP_LONG)`, `SYMBOL_SWAP_SHORT` | `.swap_long`, `.swap_short` | The definition depends on `SYMBOL_SWAP_MODE` (verify per venue in conformance, decision 2.23) | `native` |
| `SymbolInfoDouble(sym, SYMBOL_MARGIN_INITIAL)`... | `symbol_info().margin_long`, `.margin_short` (read-only; decision 1.14); the margin check is also done by the risk gate at order time (`GLT-R1015`) | Other `SYMBOL_MARGIN_*` values are not exposed | `native/compat` |
| `SymbolInfoInteger(sym, SYMBOL_DIGITS)` | `.digits` | | `native` |
| `SymbolInfoInteger(sym, SYMBOL_SPREAD)` | `data.spread(sym)` or `t.spread` | Unit is points in MQL, `dist` in Glot | `native` |
| `SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL)`, `SYMBOL_TRADE_FREEZE_LEVEL` | Handled by the runtime; hand-written checks are suggested for removal | Glot does not widen SL/TP itself: it rejects with `GLT-R2105` when too close to price or inside the freeze zone; `symbol_info().stops_level`, `.freeze_level` are readable | `native` |
| `SymbolInfoInteger(sym, SYMBOL_TRADE_MODE)`, `SYMBOL_TIME` | `.trade_mode`, `time` | | `native` |
| `SymbolInfoString(sym, SYMBOL_DESCRIPTION)`, `SYMBOL_CURRENCY_BASE`, `SYMBOL_CURRENCY_PROFIT`, `SYMBOL_CURRENCY_MARGIN` | `.description`, `.currency_base`, `.currency_profit`, `.currency_margin` | | `native` |
| `SymbolInfoTick(sym, MqlTick&)` | `t` in `on_tick(t)` (`t.bid`, `t.ask`, `t.time`) | `MqlTick.last`, `.volume`: present if the source has them | `native` |
| `SymbolInfoSessionTrade`, `SymbolInfoSessionQuote` | `symbol_info(sym).session` | | `native` |
| `SymbolSelect(sym, true)` | Declare the symbol in `universe` or `data.series` | Glot has no "Market Watch" | `native` |
| `SymbolsTotal`, `SymbolName(i, selected)` | None | The symbol list depends on the broker | `none` (`GLT-C0101`) |
| `_Symbol`, `Symbol()` | `symbol` | MQL symbol becomes a canonical `TG:...` symbol; mapped at runtime | `native` |
| `_Point`, `Point()` | `dist.points(1)` | | `native` |
| `_Digits`, `Digits()` | `symbol_info().digits` | | `native` |
| `NormalizeDouble(x, _Digits)` | Dropped | Order prices are `price`, rounded automatically; for display use formatting | `native` |
| `MathRound`, `MathFloor`, `MathCeil`, `MathAbs`, `MathMax`, `MathMin`, `MathPow`, `MathSqrt`, `MathExp`, `MathLog`, `MathSin`, `MathCos`... | `math.*` | | `native` |
| `MathRand()`, `MathSrand(seed)` | `math.random(seed)` | Different sequence from MQL; results change if the strategy uses randomness | `compat` |

### 3.5 Account

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `AccountInfoDouble(ACCOUNT_BALANCE)` | `account.balance` | `money` | `native` |
| `AccountInfoDouble(ACCOUNT_EQUITY)` | `account.equity` | `money` | `native` |
| `AccountInfoDouble(ACCOUNT_PROFIT)` | `account.equity - account.balance` | Unrealized P&L | `native` |
| `AccountInfoDouble(ACCOUNT_MARGIN)`, `ACCOUNT_MARGIN_FREE`, `ACCOUNT_MARGIN_LEVEL`, `ACCOUNT_CREDIT` | `account.margin_used`, `.margin_free`, `.margin_level`, `.credit` (read-only; decision 1.14) | | `native` |
| `AccountInfoInteger(ACCOUNT_LEVERAGE)` | `account.leverage` | | `native` |
| `AccountInfoInteger(ACCOUNT_TRADE_MODE)` | `account.mode` (`backtest \| paper \| live`) | The values `DEMO/CONTEST/REAL` map to `paper`/`live` | `compat` |
| `AccountInfoInteger(ACCOUNT_MARGIN_MODE)` | `account.type` (`netting \| hedging`) | `RETAIL_NETTING`/`EXCHANGE` become `netting`; `RETAIL_HEDGING` becomes `hedging` | `native` |
| `AccountInfoInteger(ACCOUNT_TRADE_ALLOWED)`, `ACCOUNT_TRADE_EXPERT` | Dropped | Trading permission belongs to the risk gate and the broker | `native` |
| `AccountInfoInteger(ACCOUNT_LOGIN)`, `AccountInfoString(ACCOUNT_NAME)`, `ACCOUNT_SERVER`, `ACCOUNT_COMPANY` | Not provided to code | Privacy protection: code cannot read the account number, user name, or server | `none` (`GLT-C0101`) |
| `AccountInfoString(ACCOUNT_CURRENCY)` | `account.currency` | | `native` |
| `AccountInfoDouble(ACCOUNT_MARGIN_SO_CALL)`, `ACCOUNT_MARGIN_SO_SO` | `account.margin_call_level`, `account.stop_out_level` (read-only; decision 1.14) | The broker's stop levels | `native` |
| `OrderCalcMargin(...)`, `OrderCalcProfit(...)` | No trial calculation; the risk gate checks margin when the order is placed (`GLT-R1015`), the size formula is in `data-and-trading.md` §4.3 | A trial calculation without placing an order | `none` (`GLT-C0101`) |

### 3.6 The `CTrade` class and trading library classes

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `CTrade trade;` | Declaration dropped; use the global `trade.*` | | `native` |
| `trade.Buy(volume, symbol, price, sl, tp, comment)` | `trade.buy(size = lots(volume), sl = level(sl), tp = level(tp), reason = comment)` | `price = 0` means market price; `sl`, `tp` equal to 0 mean unset (the parameter is dropped). `risk_pct` recommended | `native` |
| `trade.Sell(...)` | `trade.sell(...)` | | `native` |
| `trade.BuyLimit(volume, price, symbol, sl, tp, type_time, expiration, comment)` | `trade.buy(type = limit, price = price, ...)` | `type_time`/`expiration` become `expiry = gtc \| day \| until(t)` (`data-and-trading.md` §4.8) | `native/compat` |
| `trade.BuyStop`, `SellLimit`, `SellStop` | `trade.buy/sell(type = stop \| limit, ...)` | | `native` |
| `trade.PositionOpen(symbol, order_type, volume, price, sl, tp, comment)` | `trade.buy` or `trade.sell` per `ORDER_TYPE_BUY/SELL` | | `native` |
| `trade.PositionModify(ticket \| symbol, sl, tp)` | `trade.modify(id, sl = level(sl), tp = level(tp))` | `ticket` becomes the Glot order `id`; the converter stores a `ticket`-to-`id` mapping | `native` |
| `trade.PositionClose(symbol \| ticket, deviation)` | `trade.close(id)` or `trade.close_all()` | `deviation` becomes `max_slippage = dist.points(n)` of `trade.close` | `native` |
| `trade.PositionClosePartial(ticket, volume, deviation)` | `trade.close(id, fraction = as_pct(volume / size))` | `fraction` is relative to the current size | `native` |
| `trade.OrderOpen(symbol, order_type, volume, limit_price, price, sl, tp, type_time, expiration, comment)` | `trade.buy/sell(type = ..., price = ...)` | `limit_price` becomes `price`, the trigger price becomes `trigger` with `type = stop_limit` | `native/compat` |
| `trade.OrderModify(ticket, price, sl, tp, type_time, expiration, stoplimit)` | `trade.modify(id, price = ..., sl = ..., tp = ...)` | | `native` |
| `trade.OrderDelete(ticket)` | `trade.cancel(id)` | | `native` |
| `trade.SetExpertMagicNumber(magic)` | Dropped (`id` and `reason` replace it) | The runtime only lets code see its own orders (§4) | `native` |
| `trade.SetDeviationInPoints(n)` | `max_slippage = dist.points(n)` on every order | Attached to each order; the converter propagates it | `native` |
| `trade.SetTypeFilling(ORDER_FILLING_FOK / IOC / RETURN)` | The runtime chooses per broker | The fill type belongs to the broker; hand-set code is dropped (to verify the consequences) | `native` |
| `trade.SetAsyncMode(true)` | None | Placing orders without waiting | `none` (`GLT-C0101`) |
| `trade.SetMarginMode()`, `trade.LogLevel(...)` | Dropped | | `native` |
| `trade.ResultRetcode()`, `ResultOrder()`, `ResultDeal()`, `ResultPrice()`, `ResultVolume()`, `ResultComment()` | The `trade.buy` result (type `OrderResult`: `ok`, `order_id`, `reason`) and `on_trade(ev)` | `TRADE_RETCODE_DONE` becomes `ev.kind == filled`; rejection becomes `rejected` with a reason code | `native/compat` |
| `CPositionInfo` (`Select(symbol)`, `Volume()`, `PriceOpen()`, `StopLoss()`, `TakeProfit()`, `Profit()`, `PositionType()`, `Magic()`, `Symbol()`, `Ticket()`) | `position.*` (`size`, `avg_price`, `sl`, `tp`, `pnl`, `side`) | | `native` |
| `CSymbolInfo` (`Name`, `Refresh`, `RefreshRates`, `Ask`, `Bid`, `Point`, `Digits`, `TickSize`, `TickValue`, `LotsMin`, `LotsMax`, `LotsStep`, `ContractSize`, `StopsLevel`) | `symbol_info(sym)`; `t.ask`, `t.bid` | `Refresh`/`RefreshRates` dropped | `native` |
| `CAccountInfo` (`Balance`, `Equity`, `FreeMargin`, `Leverage`, `Currency`) | `account.*` | | `native` |
| `COrderInfo`, `CHistoryOrderInfo`, `CDealInfo` | `orders`, `trades.closed` | | `native/compat` |
| `CArrayInt`, `CArrayDouble`, `CArrayObj`, `CList` | `array<T>` | | `native` |
| `CiMA`, `CiRSI`... (indicator classes) | `ta.*` | | `native` |
| `CExpert`, `CExpertSignal`, `CExpertTrailing`, `CExpertMoney` (EA framework) | None | A large EA framework; rewrite by hand (to verify whether support is needed) | `none` (`GLT-C0308`) |

### 3.7 Positions and pending orders

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `PositionSelect(symbol)` | `position.size != 0` (netting) | `netting`: at most one position per symbol; `hedging`: use `positions.by_symbol(sym)` | `native` |
| `PositionSelectByTicket(ticket)` | `positions.get(id)` | | `native/compat` |
| `PositionsTotal()` | `positions.size()` | | `native` |
| `PositionGetSymbol(i)` | `positions[i].symbol` | | `native` |
| `PositionGetDouble(POSITION_VOLUME / POSITION_PRICE_OPEN / POSITION_SL / POSITION_TP / POSITION_PROFIT / POSITION_SWAP / POSITION_PRICE_CURRENT)` | `position.size`, `.avg_price`, `.sl`, `.tp`, `.pnl`, `.swap`, current price `close` or `data.tick().bid` | | `native` |
| `PositionGetInteger(POSITION_TICKET / POSITION_TYPE / POSITION_MAGIC / POSITION_TIME / POSITION_IDENTIFIER)` | `position.id`, `.side`, `.open_time`; `MAGIC` dropped | | `native` |
| `PositionGetString(POSITION_COMMENT / POSITION_SYMBOL)` | `position.reason`, `.symbol` | | `native` |
| `OrderSend(MqlTradeRequest, MqlTradeResult)` | `trade.*` per `action` | Table immediately below | `native` |
| `request.action = TRADE_ACTION_DEAL` | `trade.buy(...)` / `trade.sell(...)` (market) or `trade.close(...)` if there is a `position` | | `native` |
| `request.action = TRADE_ACTION_PENDING` | `trade.buy/sell(type = limit \| stop, price = ...)` | | `native` |
| `request.action = TRADE_ACTION_SLTP` | `trade.modify(id, sl, tp)` | | `native` |
| `request.action = TRADE_ACTION_MODIFY` | `trade.modify(id, price, sl, tp)` | | `native` |
| `request.action = TRADE_ACTION_REMOVE` | `trade.cancel(id)` | | `native` |
| `request.action = TRADE_ACTION_CLOSE_BY` | None | Closes a position with an opposite position (hedging); replace with closing the two positions | `none` (`GLT-C0312`) |
| `MqlTradeRequest.magic`, `.type_filling`, `.deviation`, `.comment`, `.expiration`, `.stoplimit` | Dropped; `max_slippage`; `reason`; `expiry`; `type = stop_limit` with `trigger` | | `native/compat` |
| `OrderSendAsync` | None | | `none` (`GLT-C0101`) |
| `OrderCheck(request, check)` | None; every check runs when the order is placed and returns `OrderResult.reason` | A check without placing an order | `none` (`GLT-C0101`) |
| `OrdersTotal()` (MQL5: pending orders) | `orders.count()` | MQL4 differs (§4) | `native` |
| `OrderGetTicket(i)`, `OrderSelect(ticket)` | `orders[i]`, `orders.get(id)` | | `native/compat` |
| `OrderGetDouble(ORDER_PRICE_OPEN / ORDER_SL / ORDER_TP / ORDER_VOLUME_CURRENT)`, `OrderGetInteger(ORDER_TYPE / ORDER_MAGIC / ORDER_TIME_SETUP)`, `OrderGetString(ORDER_SYMBOL / ORDER_COMMENT)` | Fields of `orders[...]` (`price`, `sl`, `tp`, `size`, `type`, `created`, `symbol`, `reason`) | | `native` |
| `HistorySelect(from, to)`, `HistorySelectByPosition(id)` | `trades.closed_since(from)` then filter `exit_time <= to` | | `native/compat` |
| `HistoryDealsTotal()`, `HistoryDealGetTicket(i)` | `trades.closed.size()`, `trades.closed[i]` | An MQL5 deal is each individual fill; a closed Glot trade is a position: one position can have several deals | `compat` |
| `HistoryDealGetDouble(DEAL_PROFIT / DEAL_VOLUME / DEAL_PRICE / DEAL_COMMISSION / DEAL_SWAP)`, `HistoryDealGetInteger(DEAL_ENTRY / DEAL_TYPE / DEAL_TIME / DEAL_MAGIC)` | `pnl`, `size`, `entry_price`/`exit_price`, `commission`, `swap`, `exit_time` | `DEAL_ENTRY_IN`/`OUT` become the entry/exit of `ClosedTrade` (verify in conformance, decision 2.30) | `compat` |
| `HistoryOrdersTotal()`, `HistoryOrderGet*` | `trades.closed` | | `compat` |

### 3.8 Variables, parameters, classes, preprocessor

| MQL5 | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `input int X = 5;` | `input X = 5` | A trailing line comment `// Title` becomes `title` | `native` |
| `input group "Group name"` | `group = "Group name"` on the following `input`s | | `native` |
| `input ENUM_X x = X_A;` | `input x = choice("A", "B")` or `enum` | An MQL `enum` becomes a Glot `enum` | `native` |
| `sinput int X = 5;` | `input X = 5 (optimize = false)` (spec §8) | The parameter is excluded from optimization | `native` |
| `extern` (old MQL4, §4) | `input` | | `native` |
| `static int x;` (inside a function) | `var x` | `static` persists across calls; `var` persists across bars and is restored on every tick (to verify: `varip` when persistence across ticks is needed) | `native` |
| Global variable (file level) | Program-level `var` (an `expert` has plain variables for the whole session: spec §5) | | `native` |
| `const` | `const` | | `native` |
| `#define NAME value` | `const NAME = value` | `#define` with parameters (function macros): not supported | `native/none` (`GLT-C0307`) |
| `#property copyright`, `link`, `version`, `description`, `strict` | Package metadata (manifest) | `strict` becomes the default | `native` |
| `#property indicator_chart_window` / `indicator_separate_window` | `overlay = true` / `overlay = false` | | `native` |
| `#property indicator_buffers`, `indicator_plots`, `indicator_color1`..., `SetIndexBuffer`, `PlotIndexSetInteger`... | `plot(series, "name", color = ...)` | Buffers become series plotted directly | `native` |
| `#include <Trade\Trade.mqh>`, `<Trade\PositionInfo.mqh>`, `<Trade\SymbolInfo.mqh>`, `<Trade\AccountInfo.mqh>` | Dropped (native API) | Library classes are replaced per §3.6 | `native` |
| `#include <Math\Stat\*.mqh>`, `<Arrays\*.mqh>`, `<Indicators\*.mqh>`, `<Expert\*.mqh>` | `math`, `array`, `ta`; `Expert\*` not supported | | `native/none` |
| `#include "file.mqh"` (user's own) | `import` of the converted Glot library | The converter converts the `.mqh` file into a `library` | `native` |
| `#import "x.dll"` | None | Calls external binary code | `none` (`GLT-C0303`) |
| `class A { ... }` | `class A { ... }` | `public`/`private` (dropped), pointer `*` (dropped) | `native` |
| `class B : public A` (inheritance) | Flatten: copy the fields and methods of `A` into `B`; or `interface` + `impl` | Spec §4.5: no multi-level inheritance. `virtual` becomes `interface`; `dynamic_cast` is not supported | `native/none` (`GLT-C0308`) |
| `struct S { ... }` | `struct S { ... }` | An MQL5 `struct` can contain methods: it becomes a `class` (a Glot `struct` has no methods) | `native` |
| `template<typename T>` | Generic `fn f<T>(...)` | A class `template` becomes `class C<T>` (grammar `class_decl` has `generics`) | `native` |
| `enum E { A, B }` | `enum E { a, b }` | | `native` |
| `typedef`, function pointers | None | | `none` (`GLT-C0307`) |
| `new` / `delete`, `CObject*` | No pointers: use `class` | `new X` becomes `X { ... }`; `delete` dropped (reference counting) | `native` |
| `GlobalVariableSet/Get/Check/Del/Temp/Flush`, `GlobalVariablesDeleteAll` | Program-level `var` | Used to keep state between runs of the same EA: a Glot `var` lives for the whole session; to persist across restarts, `var` and program-level variables of an `expert` are checkpointed and restored when the same package and inputs run again (`data-and-trading.md` §9.5) | `native/none` (`GLT-C0305`) |
| `FileOpen`, `FileRead*`, `FileWrite*`, `FileClose`, `FileDelete`, `FileCopy`, `FileFind*`, `FileIsExist`, `FileSeek` | None | No file reads or writes (§12) | `none` (`GLT-C0302`) |
| `WebRequest`, `SocketCreate`, `SocketConnect`, `SocketSend`, `SocketRead` | None | No network (§12) | `none` (`GLT-C0302`) |
| `StringFormat`, `StringLen`, `StringSubstr`, `StringFind`, `StringReplace`, `StringToUpper`, `StringToLower`, `StringSplit`, `StringConcatenate`, `StringTrimLeft/Right`, `StringCompare`, `StringGetCharacter`, `StringToDouble`, `StringToInteger`, `IntegerToString`, `DoubleToString`, `TimeToString` | `str.format`, `str.len`, `str.substring`, `str.pos`, `str.replace`, `str.upper`, `str.lower`, `str.split`, `+`, `str.trim`, `==`, `str.to_number`, `str.format("{x:.2f}")` | | `native` |
| `TimeCurrent()` | `timenow` (time supplied by the VM) | MQL: the broker server time of the last tick; Glot: UTC time from the runtime. The report records the difference | `native` |
| `TimeTradeServer()` | `timenow` | Same as above; a server time zone difference needs `tz` | `native` |
| `TimeGMT()` | `timenow` | UTC | `native` |
| `TimeLocal()`, `TimeGMTOffset()` | None | The user's machine time makes results differ by machine | `none` (`GLT-C0306`) |
| `GetTickCount()`, `GetMicrosecondCount()`, `GetTickCount64()` | None | System clock (§12) | `none` (`GLT-C0306`) |
| `TimeToStruct(t, MqlDateTime&)`, `StructToTime` | `time.year(t, tz)`, `time.month`, `time.day`, `time.hour`, `time.minute`, `time.second`, `time.dayofweek`, `timestamp(...)` | `day_of_week`: MQL 0 is Sunday; Glot follows ISO, Monday = 1 (`core.md` §5.3; decision 1.27) | `native` |
| `MQLInfoInteger(MQL_TESTER)`, `MQL_OPTIMIZATION`, `MQL_VISUAL_MODE`, `MQL_TRADE_ALLOWED`, `MQL_DEBUG` | `account.mode` (`backtest`, `paper`, `live`; `data-and-trading.md` §6.5) | Code that behaves differently between testing and live is a risk; the converter flags it | `compat` |
| `TerminalInfoInteger`, `TerminalInfoString`, `TerminalInfoDouble` | None | Installation info | `none` (`GLT-C0101`) |
| `Print(...)`, `PrintFormat(...)` | `log.info(...)` | | `native` |
| `Alert(...)` | `alert(message)` and `log.warn` | The dialog is replaced by an app notification | `native` |
| `Comment(...)` | `table.new` or `label.new` in a chart corner | | `native/compat` |
| `SendNotification(msg)` | `alert(msg)` (push channel via the app) | | `native` |
| `SendMail(...)` | None (spec §15: app, webhook, Telegram) | | `none` (`GLT-C0101`) |
| `PlaySound(...)` | None | | `none` (`GLT-C0101`) |
| `ObjectCreate(0, name, OBJ_HLINE / OBJ_VLINE / OBJ_TREND / OBJ_TEXT / OBJ_LABEL / OBJ_RECTANGLE / OBJ_ARROW...)` | `hline`, `line`, `label`, `box`, `plotshape`... (`draw.*`) | `OBJ_LABEL`, `OBJ_BUTTON`, `OBJ_EDIT`: UI controls: not supported. Drawing objects are for viewing only | `native/none` (`GLT-C0310`) |
| `ObjectSetInteger`, `ObjectSetDouble`, `ObjectSetString`, `ObjectMove`, `ObjectDelete`, `ObjectFind`, `ObjectsTotal`, `ObjectsDeleteAll`, `ObjectGet*` | Properties and functions of `draw.*` | | `native/compat` |
| `ChartID`, `ChartSetInteger`, `ChartGetInteger`, `ChartApplyTemplate`, `ChartScreenShot`, `ChartOpen`, `ChartClose`, `ChartRedraw`, `ChartNavigate`, `ChartIndicatorAdd`... | None | Chart control | `none` (`GLT-C0311`) |
| `MarketBookAdd`, `MarketBookGet`, `MarketBookRelease` | None | Depth of market | `none` (`GLT-C0309`) |
| `EventSetTimer`, `EventSetMillisecondTimer`, `EventKillTimer` | §3.1 | | `native` |
| `ResourceCreate`, `ResourceReadImage`, `#resource` | None | | `none` (`GLT-C0101`) |
| `DatabaseOpen`, `Database*` | None | Local database | `none` (`GLT-C0302`) |
| `CryptEncode`, `CryptDecode` | None | | `none` (`GLT-C0101`) |

---
