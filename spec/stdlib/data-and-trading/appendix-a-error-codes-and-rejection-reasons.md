# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing: Appendix A: error codes and rejection reasons

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## Appendix A: error codes and rejection reasons

New codes are **proposals**; the library-wide error registry (including these codes) is in [error-codes.md](../error-codes.md). A code that duplicates an existing one is marked `(existing)`. Prefix `E` = compile error, `W` = compile warning, `R` = rejection reason or run-time error.

### A.1 Compile time

| Code | Meaning | Suggested fix |
| --- | --- | --- |
| `GLT-E0101` (existing) | `lookahead = on` in `strategy`/`expert` | `lookahead = off` |
| `GLT-E0102` (existing) | A value from an unclosed higher-timeframe bar enters an order | Use `[1]` or `lookahead = off` |
| `GLT-E0201` (existing) | Stateful function in a branch | Compute outside the branch |
| `GLT-E0212` (README) | Parameter must be `simple` | Use a constant or `input` |
| `GLT-E0213` (README) | Index out of range (table cell, array) | |
| `GLT-E0221` | Canonical symbol `TG:...` not in the catalog | Check the symbol name |
| `GLT-E0222` | Malformed `session(...)` string | See 3.1 |
| `GLT-E0223` | Exceeds the resource level's `data.series` count | Reduce symbols/timeframes or run at a higher resource level |
| `GLT-E0301` (existing) | `risk_pct` without `sl` | Add `sl` |
| `GLT-E0311` | `price`/`trigger` other than the literal `na` with `type = market`; compile time for a literal `type`, run time otherwise (decisions 1.109, 1.110) | Remove |
| `GLT-E0312` | Missing or `na` `price` (or `trigger`) for a pending order; compile time for a literal `type`, run time otherwise (decision 1.110) | Add |
| `GLT-E0313` | `dist.r` or `r(n)` outside a context with `sl` | Add `sl` or use another kind |
| `GLT-E0314` | `tp` levels out of order or total percentage > 100% | Sort, reduce |
| `GLT-E0315` | `trail` missing or has extra `dist`/`follow` | Choose one |
| `GLT-E0316` | `trade.close` passes both `fraction` and `qty` | Choose one |
| `GLT-E0401` (existing) | Exceeds step, memory, or `on_init` time limit | |
| `GLT-E0501` (existing) | Forbidden I/O (files, network, processes, environment and login, wall clock; full list in the registry, decision 1.76) | |
| `GLT-E0611` | `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` in a branch or loop | Call at the top level |
| `GLT-E0612` | `plot*` outside the chart-timeframe `on_bar` in an `expert` | |
| `GLT-E0613` | Exceeds the count of `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` | |
| `GLT-E0614` | `offset < 0` in `strategy`/`expert` | Use `offset >= 0` |
| `GLT-E0701` (existing) | `trade.*` or `risk` in an `indicator` | Change to `strategy` |
| `GLT-E0702` | `on_*` outside an `expert` | |
| `GLT-E0703` | Duplicate `on_*` declaration | |
| `GLT-E0704` | `expert` with no `on_*` | |
| `GLT-E0705` | `alertcondition` outside an `indicator` | Use `alert` |
| `GLT-E0803` (existing) | Adding `money` to `float` | `money(x, currency)` |
| `GLT-E1002` | A marketplace product is missing `reason` in `trade.*` | Add `reason` |
| `GLT-W0301` (existing) | Using `lots` | `risk_pct` or `equity_pct` |
| `GLT-W0311` | `expiry` written for a `market` order | Remove |
| `GLT-W0611` | `plotcandle/plotbar` violates `high >= max(...)` | |
| `GLT-W0612` | Too many late drawing objects | |
| `GLT-W0801` | Absolute `bar_index` in an order condition | Use a difference |
| `GLT-W0802` | Raw broker symbol instead of canonical symbol | Use `TG:...` |
| `GLT-W0803` | `session` without `tz` | Add `tz` |
| `GLT-W0804` | `account.mode` in an order condition | Remove |
| `GLT-W0805` | `dist.pips` with crypto, equities, or a symbol with no `pip` | Use `dist.price`, `dist.atr` |
| `GLT-W0806` | `alert` carrying an order string (code converted from Pine) | Use `trade.*` |

### A.2 Run time (`reason.code` of `OrderResult` and session stop)

| Code | Short name | Meaning |
| --- | --- | --- |
| `GLT-R0201` | `SYMBOL_UNAVAILABLE` / `AMBIGUOUS` | Symbol not at the broker, or several candidates that cannot be told apart; in a backtest, a `universe` symbol with no bars in the data range |
| `GLT-R0202` | `SERIES_LIMIT` | Exceeds the `data.series` count at run time |
| `GLT-R0203` | `INTRABAR_LIMIT` | `data.intrabar` array too large |
| `GLT-R0301` | `ACCOUNT_TYPE_MISMATCH` | Declared `netting/hedging` differs from the real account |
| `GLT-R0401` | `NO_FX_RATE` | No reference price to convert |
| `GLT-R0501` | `EVENT_QUEUE_OVERFLOW` | `on_tick` too slow, ticks dropped |
| `GLT-R0502` | `CATCH_UP` | Catching up after a restart, orders temporarily blocked |
| `GLT-R1001` | `KILL_SWITCH` | Kill switch or pause is on |
| `GLT-R1002` | `TRADING_HOURS` | Outside trading hours |
| `GLT-R1003` | `NEWS_BLOCK` | Inside a news window |
| `GLT-R1004` | `COOLDOWN` | Resting after a loss |
| `GLT-R1005` | `CONSECUTIVE_LOSSES` | Too many consecutive losses |
| `GLT-R1006` | `MAX_TRADES_PER_DAY` | Daily order count exceeded |
| `GLT-R1007` | `MAX_SPREAD` | Spread too wide or no data |
| `GLT-R1008` | `MAX_OPEN_POSITIONS` | Position count exceeded |
| `GLT-R1009` | `MAX_POSITIONS_PER_SYMBOL` | Per-symbol position count exceeded |
| `GLT-R1010` | `MAX_PORTFOLIO_RISK` | Portfolio risk exceeded |
| `GLT-R1011` | `MAX_DAILY_LOSS` | Daily loss exceeded |
| `GLT-R1012` | `MAX_WEEKLY_LOSS` | Weekly loss exceeded |
| `GLT-R1013` | `MAX_DRAWDOWN` | Drawdown exceeded |
| `GLT-R1014` | `SLIPPAGE_EXCEEDED` | Fill price deviates beyond `max_slippage` |
| `GLT-R1015` | `INSUFFICIENT_MARGIN` | Not enough margin |
| `GLT-R2002` | `DUPLICATE_ID` | `id` already used for an existing position or pending order |
| `GLT-R2003` | `UNKNOWN_TARGET` | `id`/`order_id` does not exist or is fully filled/closed |
| `GLT-R2101` | `QTY_BELOW_MIN` | Volume after rounding is below `min_qty` |
| `GLT-R2102` | `QTY_ABOVE_MAX` | Exceeds `max_qty` or `max_qty_total` |
| `GLT-R2104` | `SL_NA` | `risk_pct` but `sl` is `na` |
| `GLT-R2105` | `STOPS_LEVEL` | SL/TP/price too close to the price (below `stops_level`), or a modify or cancel inside `freeze_level` (4.15) |
| `GLT-R2106` | `PRICE_SIDE` | Price on the wrong side of the market, or SL/TP on the wrong side |
| `GLT-R2107` | `NOT_TRADABLE` | Symbol `disabled`, `close_only`, or the exchange is closed |
| `GLT-R2108` | `REDUCE_ONLY_NO_POSITION` | `reduce_only` with no position to reduce |
| `GLT-R2109` | `EXPIRY_PAST` | `expiry` in the past |
| `GLT-R2110` | `NA_INPUT` | A required parameter is `na` at run time |
| `GLT-R2111` | `MODIFY_FIELD` | `trade.modify` changes a parameter that cannot change for this target (§4.13) |
| `GLT-R3001` | `BROKER_REJECT` | Broker rejected (with the broker code in `detail.broker_code`) |
| `GLT-R3002` | `REQUOTE` | Price changed, the order was asked to requote |
| `GLT-R3003` | `TIMEOUT` | Broker did not respond in time |
| `GLT-R3004` | `MODE_BLOCKED` / `AI_FORBIDDEN` / `OUTSIDE_MANDATE` | `live` mode not enabled or not confirmed; or called from AI/MCP; or an agent order outside the user's mandate |
| `GLT-R3005` | `PLATFORM_LIMIT` | Platform or broker limit (8.6) |

Codes `GLT-R2001` (generic bad parameter) and `GLT-R2103` (reserved) are left empty.

The runtime never auto-retries a broker rejection (`GLT-R3002`, `GLT-R3003`). It raises `on_trade` with `kind = rejected` and the program decides. The one exception: transport errors before the broker answers are retried once within `max_slippage` time (decision 1.11).
