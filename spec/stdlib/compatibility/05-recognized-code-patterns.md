# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.2: 5. Recognized code patterns

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 5. Recognized code patterns

The converter recognizes patterns before translating line by line. Each pattern has how it is recognized, its Glot form, and the line written into the report. The user can choose "stay close to the original" or "native Glot form" when the two forms differ in meaning.

| Pattern | How it is recognized | Glot form | Report / note |
| --- | --- | --- | --- |
| **New bar** (MQL5) | `static datetime last = 0; datetime t = iTime(_Symbol, tf, 0); if (t == last) return; last = t;` | `on_bar(tf) { ... }` | Example 4 in `conversion-examples.md`. The timing changes from "first tick of a new bar" to "bar close" |
| **New bar** (MQL4) | `if (Time[0] != lastTime) { lastTime = Time[0]; ... }` or `Volume[0] == 1` or `iBars(...) != lastBars` | `on_bar(tf) { ... }` | Index `[1]` of the original code (the bar that just closed) becomes `[0]` inside `on_bar`; the converter shifts indexes accordingly |
| **New bar** (Pine) | `ta.change(time) != 0` or `barstate.isnew` | Program body (`calc_on = close`) | Pine runs on every closed bar over history by default |
| **Reversed array** | `ArraySetAsSeries(a, true)` then `CopyBuffer(h, b, start, count, a)` / `CopyClose(...)` | `a[i]` becomes the series `[start + i]` (newest bar is `[0]`) | Example 4: `CopyBuffer(hFast, 0, 1, 2, f)` with `f[0]`, `f[1]` becomes `fast[1]`, `fast[2]` at "running on a tick" time; inside `on_bar` it becomes `fast[0]`, `fast[1]` |
| **Non-reversed array** | `CopyBuffer` without `AsSeries`: `a[0]` is oldest, `a[count - 1]` is newest | `a[i]` becomes the series `[start + count - 1 - i]` | The report notes it was reversed; recommends rewriting with series |
| **Enter one contract / fixed lot** | Pine `strategy.entry(id, dir)` without `qty` plus `default_qty_value = 1`; MQL `Lots = 0.1` | Choose one: `lots(x)` (close to original, lower portability score) or `risk_pct(1%)` with `sl` | Examples 3, 4. Warning `GLT-W0301` if `lots` is kept |
| **Filter orders by magic number** | `for (i = OrdersTotal() - 1; i >= 0; i--) { OrderSelect(i, SELECT_BY_POS); if (OrderMagicNumber() != Magic \|\| OrderSymbol() != Symbol()) continue; ... }` or `PositionGetInteger(POSITION_MAGIC) == Magic` | Iterate the program's `positions`, drop the magic condition | The runtime only provides the program's own orders; manual orders are invisible. If the original deliberately manipulates another EA's orders (different magic), it cannot be converted (`GLT-C0312`) |
| **Check there are no orders** | `OrdersTotal() == 0`, `PositionsTotal() == 0`, `!PositionSelect(_Symbol)` | `position.size == 0` with `risk { max_open_positions = 1 }` | Example 5. The limit is enforced by the risk gate, not only by code |
| **Manual lot sizing by % risk** | Uses `AccountBalance()` or `AccountInfoDouble(ACCOUNT_BALANCE)`, `MarketInfo(MODE_TICKVALUE)` or `SYMBOL_TRADE_TICK_VALUE`, the SL distance, `MODE_LOTSTEP`, and clamps to `MODE_MINLOT`/`MODE_MAXLOT`, often `MathFloor(lot / step) * step` | `size = risk_pct(x)` with `sl` | Glot computes from equity (`equity`), the original uses balance (`balance`): results differ slightly. The converter only converts when it is sure it recognized the formula; otherwise it keeps the manual code and raises `GLT-W0301` |
| **Pip normalization** | `if (Digits == 3 \|\| Digits == 5) pip = Point * 10; else pip = Point;` | `dist.pips(n)` | The `pip` variable is dropped |
| **Close all** | A `for` loop over orders with `OrderClose` or `PositionClose`, `trade.PositionClose` | `trade.close_all()` | Only the program's orders |
| **Move SL to break-even** | `OrderModify(ticket, price, OrderOpenPrice(), tp)` when profit is sufficient | `break_even = be(at = ...)` in the entry order, or `trade.modify(id, sl = level(position.avg_price), reason = "move_to_be")` | Example in spec §9.3 |
| **Manual trailing stop** | A per-tick loop: if price is more than `n` points from the SL, `OrderModify` moves it up | `trailing = trail(dist = dist.points(n))` in `trade.buy/sell` (or `trade.modify` when custom logic is needed) | Glot moves the SL on closed bars in `strategy`, per tick (batched once per second) in an `expert` with `on_tick`: results may differ from the original, and the report records it |
| **Trading-hours filter** | `Hour() >= 7 && Hour() < 20` or `if (!(TimeHour(TimeCurrent()) >= ...))` | `input sess = session("0700-2000", tz = "...")` with `risk { trading_hours = sess }` | `tz` must be chosen; the original follows broker server time |
| **Spread filter** | `MarketInfo(Symbol(), MODE_SPREAD) > MaxSpread` | `risk { max_spread = dist.points(n) }` | |
| **Hand-written daily loss limit** | Sums `OrderProfit()` of orders closed during the day and compares with a threshold | `risk { max_daily_loss = x% }` | Converted only when clearly recognized; the risk gate enforces more strictly |
| **`OrderSend` retry loop** | `while (tries < 3) { ticket = OrderSend(...); if (ticket > 0) break; Sleep(1000); RefreshRates(); }` | A single `trade.buy(...)` call; drop the loop | The runtime returns a rejected `OrderResult` with `GLT-R3002` (requote) or `GLT-R3003` (expired). The runtime never auto-retries a broker rejection: it raises `on_trade` with `kind = rejected` and the program decides; transport errors before the broker answers are retried once within `max_slippage` time (decision 1.11). `Sleep` is dropped with a notice |
| **`ta.*` inside an `if` branch** (Pine) | Calls `ta.rsi(...)` inside `if` or `for` | Hoist out of the branch | Error `GLT-E0201`; if it cannot be hoisted, `@conditional_state` and a report entry |
| **`request.security` with look-ahead** (Pine) | `lookahead_on` without `[1]` | `data.series(..., lookahead = off)` | Example 2: reports a trade count that existed only thanks to look-ahead |
| **`request.security` without look-ahead** (Pine) | `request.security(sym, tf, close[1], lookahead = barmerge.lookahead_on)` (the standard pattern for reading a closed higher-timeframe bar) | `data.series(sym, tf, lookahead = off).close` | Both mean the same: the latest closed higher-timeframe bar; the converter reports "behavior preserved" |
| **One order per bar via repeated `strategy.exit`** (Pine) | `strategy.exit` called every bar with `stop`/`limit` computed from the entry price | `trade.modify(id, sl, tp)` every bar, or `sl`/`tp` at entry | Pick the shortest form when the SL/TP levels do not change |
| **`var` counter** (Pine) | `var int count = 0` | `var count = 0` | Same |
| **`Comment()` info panel** (MQL) | `Comment("Profit: ", profit, "\n...")` | `draw.table` | View only; does not affect decisions |
| **Pine position reversal** | `strategy.entry("S", strategy.short)` while long | `trade.close_all()` then `trade.sell(...)` | The report notes the reversal (`GLT-W0201`) |

---
