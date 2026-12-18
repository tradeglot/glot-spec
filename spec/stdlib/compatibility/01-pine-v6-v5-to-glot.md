# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.3: 1. Pine v6 / v5 to Glot

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 1. Pine v6 / v5 to Glot

Glot shares no data types with Pine: the tables below point to `ta.md` (indicators), `core.md` (`math`, `str`, `array`, `map`, `matrix`, `time`, `color`), and `data-and-trading.md` (`data`, `symbol`, `trade`, `position`, `orders`, `account`, `risk`, `alert`, `draw`). If a Glot function name differs, the name in those files wins over the one here.

### 1.1 Program declaration

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `//@version=5` or `//@version=6` | `glot 0.3` (first line) | The Pine version is recorded in the report; it does not appear in Glot code | `native` |
| `indicator(title, ...)` | `indicator "title" (...)` | Places no orders (`GLT-E0701`) | `native` |
| `strategy(title, ...)` | `strategy "title" (...)` | Runs every bar; places orders with `trade.*` | `native` |
| `library(title, overlay)` | `library "title" version 1.0.0` | A Pine library has no version number in its declaration; the converter asks for one (default `1.0.0`) | `native` |
| `import user/lib/1 as l` | `import "user/lib" @1 as l` | Version locked in `glot.lock`; Pine libraries must be converted first | `native` |
| `export` (function, UDT) | `export fn`, `export struct` | Same meaning | `native` |
| `//@description`, `//@function`, `//@param` | `/// ...` | Generates documentation and editor hints | `native` |
| `//@strategy_alert_message` | None | Alert messages use `alert(message)` or `reason` | `native` |

### 1.2 Parameters of `indicator()` and `strategy()`

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `overlay` | `overlay` | Same | `native` |
| `shorttitle` | Dropped | Glot has one name; the UI derives the short name from the full name | `native` |
| `format`, `precision`, `scale` | `format` becomes the `format` parameter of `plot` (`inherit \| price \| percent \| volume \| number`); `precision`, `scale` dropped | Does not affect computation | `native` |
| `max_bars_back` | Dropped | Glot infers depth from the largest index (§4.2); for dynamic indexes use `history(x, max = N)` | `native` |
| Function `max_bars_back(var, n)` | `history(x, max = n)` | Same purpose | `native` |
| `timeframe` (of `indicator`) | `timeframe = M15` in the declaration | The indicator runs on a timeframe other than the chart's | `native` |
| `timeframe_gaps` | `align = fill_forward \| skip \| na` (only with `universe`); for other timeframes use `data.series` | No equivalent parameter for a single `indicator`: dropped and noted in the report | `native` |
| `explicit_plot_zorder` | Dropped | Draw order follows the order of `plot` calls | `native` |
| `max_lines_count`, `max_labels_count`, `max_boxes_count`, `max_polylines_count` | Dropped | Drawing objects default to 500 per kind (spec §9.2, §13) | `native` |
| `calc_bars_count` | Dropped | Number of bars run follows the package's history limit (§13) | `native` |
| `dynamic_requests` (v6) | Dropped | `data.series` is always a dynamic call; the number of distinct calls is limited by resource level (spec §13) | `native` |
| `behind_chart` | Dropped | Rendering is up to the UI | `native` |
| `pyramiding` | `risk { max_open_positions = N }` | Pine: the maximum number of same-direction entries; Glot counts open positions, not same-direction entries; they differ when several entries merge into one `netting` position (verify in conformance, decision 2.30) | `native/compat` |
| `calc_on_every_tick` | `calc_on = tick` | Same; the code must pass `repaint_check` | `native` |
| `calc_on_order_fills` | None | Reruns the program body after each fill; use `expert` with `on_trade` | `none` (`GLT-C0401`) |
| `process_orders_on_close` | `fill = pine, process_on_close = true` (decision 1.10) | Market orders created on a bar fill at that bar's close instead of the next bar's open. Backtest only; live trading ignores it and always uses the broker fill. No longer raises `GLT-W0201` | `native` |
| `backtest_fill_limits_assumption` | Dropped; limit fills follow the `fill` model (raises `GLT-W0201`) | A limit fills only when price trades through it by that many ticks | `compat` |
| `fill_orders_on_standard_ohlc` | `fill = pine` (default) | For non-standard bars (Heikin Ashi) fills use standard OHLC; Glot has no non-standard bars (§1.5) | `compat` |
| `use_bar_magnifier` | `fill = mt5` (uses M1 or ticks) | Higher precision inside the bar; differs from Pine's method (to verify) | `native` |
| `default_qty_type = strategy.fixed`, `default_qty_value` | `size = lots(value)` | Pine "contracts" (stocks, coins) are not forex lots; `lots` raises `GLT-W0301`; `risk_pct` recommended | `native` |
| `default_qty_type = strategy.percent_of_equity` | `size = equity_pct(value)` | Same meaning: percent of notional equity | `native` |
| `default_qty_type = strategy.cash` | `size = notional(cash)` (`data-and-trading.md` §4.3) | Computes size from an amount of money; `notional` exports to TGS-13 as `equity_pct` | `native` |
| `initial_capital` | Backtest config `AccountSpec.capital` (`ml-and-testing.md` §4.2); at run time read `account.initial_balance` | Not in Glot code | `native` |
| `currency` | Backtest config `AccountSpec.currency` | Pine converts at the exchange rate; Glot uses the account currency | `native` |
| `commission_type`, `commission_value` | `commission.pct`, `commission.per_trade`, `commission.per_lot` in `costs` | `strategy.commission.percent` becomes `pct`; `cash_per_order` becomes `per_trade`; `cash_per_contract` becomes `per_lot` (ml-and-testing.md §6.7) | `native` |
| `slippage` (number of ticks) | `slippage.fixed(dist.points(n))` in `costs` | Pine's tick is `syminfo.mintick`; `dist.points` uses the symbol's smallest price step | `native` |
| `margin_long`, `margin_short` | `leverage` in the backtest config's `AccountSpec` (`ml-and-testing.md` §4.2); margin values are read from `account.margin_*` and `symbol_info().margin_long/margin_short` (decision 1.14) | Pine uses a percentage margin ratio, Glot uses leverage | `native` |
| `close_entries_rule` (`FIFO`, `ANY`) | None | `netting` merges into one position; `hedging` closes by `id` | `none` (`GLT-C0401`) |
| `risk_free_rate` | Backtest config `rf` | Used in Sharpe/Sortino | `native` |

### 1.3 `input.*`

Glot infers the type from the default value (spec §8). The parameters `title`, `minval`→`min`, `maxval`→`max`, `step`, `group`, `tooltip` have corresponding names; `inline`, `confirm`, `display`, `active` are display-only, so the converter drops them and notes it in the report.

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `input(defval, ...)` | `input name = defval (...)` | Type inferred from `defval` | `native` |
| `input.int(defval, title, minval, maxval, step, tooltip, inline, group, confirm, options)` | `input n = 14 (title, min, max, step, group)` | `options` becomes `choice(...)` if the values are discrete numbers (`choice` accepts numbers, spec §8) | `native` |
| `input.float(...)` | `input x = 1.5 (...)` | Same | `native` |
| `input.bool(...)` | `input on = true` | Same | `native` |
| `input.string(defval, options = [...])` | `input mode = choice("a", "b", "c")` | `defval` is the first choice; empty `options` means a free string | `native` |
| `input.source(defval, ...)` | `input src = close` (price source, spec §8) | The source is `close`, `hl2`...; the name is preserved | `native` |
| `input.timeframe(defval, ...)` | `input tf = H1` | Pine's `""` (chart timeframe) becomes `timeframe` | `native` |
| `input.session(defval, ...)` | `input sess = session("0700-2300", tz = "...")` | Pine inputs have no time zone; the converter asks for `tz` | `native` |
| `input.symbol(defval, ...)` | `input sym = symbol` or `input sym = "TG:FX:XAUUSD"` | Pine symbols (`BINANCE:BTCUSDT`) convert to canonical `TG:...` symbols via the TradeGlot catalog's mapping table (`data-and-trading.md` §2.4) | `native` |
| `input.color(defval, ...)` | `input c = #3D8BFF` | Opacity converts as in the §0 table | `native` |
| `input.price(defval, ...)` | `input lvl = 4100.0` then `as_px(lvl)` when used as a price level (`core.md` §2.2) | Pine lets you click a price on the chart; Glot shows a numeric field with a `px` label | `native` |
| `input.time(defval, ...)` | `input t = timestamp(2026, 1, 5, 0, 0, 0, "UTC")` (`core.md` §5.4) | Pine enters time in the chart's time zone; Glot needs an explicit `tz` | `native` |
| `input.text_area(defval, ...)` | `input txt = "..."` (string field; no separate multi-line type) | Multi-line string | `native` |
| `input.enum(defval, ...)` (v6; verify in conformance, decision 2.28) | `input t = Trend.up` | Enum becomes a Glot `enum` | `native` |

### 1.4 Variables, types, control flow

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `x = expr` (no `var`) | `let x = expr` | Recomputed every bar | `native` |
| `x = expr` then `x := expr2` in the same bar | `mut x = expr` then `x = expr2` | `:=` becomes `=` on a `mut` or `var` variable | `native` |
| `var x = v` | `var x = v` | Initialized once, restored at the start of each bar on every tick | `native` |
| `varip x = v` | `varip x = v` | Persists across ticks within a bar | `native` |
| `var x = na` (type unclear) | `var x: float<px>? = na` | An optional type is required when there is no value yet (§4.3) | `native` |
| `+=`, `-=`, `*=`, `/=`, `%=` | Same | Same | `native` |
| `int`, `float`, `bool`, `string`, `color` | `int`, `float`, `bool`, `string`, `color` | Pine's float becomes `float` with an automatically inferred unit label | `native` |
| `bool` can be `na` (v5) | `bool` is never `na` (`true`/`false`) | v6 also drops `na` for `bool`; `na(boolExpr)` becomes `false` | `native` |
| `simple`, `series`, `const`, `input` (qualifiers) | `simple int` on parameters; the rest inferred automatically | Indicator length must be `simple` (`GLT-E0212`) | `native` |
| `na`, `na(x)` | `na`, `x is na` | The comparison `x == na` is always `false` in both | `native` |
| `nz(x)`, `nz(x, y)` | `x ?? 0`, `x ?? y` | Same | `native` |
| `fixnan(x)` | `ta.fixnan(x)` (`ta.md` §8) | Replaces `na` with the previous valid value | `native` |
| `type Foo` (UDT) with default values | `struct Foo { ... }` | Field default: `field: float = 0.0` (grammar `field`, `core.md` §10.1) | `native` |
| `Foo.new(...)` | `Foo { ... }` or a constructor function | Same meaning; Pine UDTs pass by reference, Glot `struct` by value (to verify) | `native` |
| `method f(this)` on a UDT | `class` with `fn f(self)` | `class` passes by reference count; a Pine UDT with `method` becomes a `class` when it has methods (Glot `struct` has no methods) | `native` |
| `method f(array<int> id)` (method on a built-in type) | `fn f(id: array<int>)` | Called as `f(x)`; the converter changes every `x.f()` to `f(x)` | `native` |
| `=> f(x) =` one-line function | `fn f(x) = ...` | Same | `native` |
| `[a, b] = f()` (tuple) | Returns a named-field `struct`; `[a, b] = f()` becomes `let r = f()` then `r.a`, `r.b` | `ta.macd`, `ta.bb`... return per `ta.md` | `native` |
| `array<T>`, `matrix<T>`, `map<K, V>` | `array<T>`, `matrix<T>`, `map<K, V>` | `map` iterates in insertion order in both | `native` |
| `enum` (v6) | `enum` | Same | `native` |
| `if` (an expression) | `if` (an expression) | Same | `native` |
| `switch` | `match` | A conditionless `switch` becomes `match { cond => ... }` | `native` |
| `for i = a to b by s` | `for i in a..=b` (step other than 1 uses `while` or a function) | Pine's upper bound includes `b`; Glot's `a..=b` also includes `b` (`a..b` does not). Pine counts down automatically when `a > b`, Glot does not (`b < a` is an empty range): if the direction is unknown, convert to `while` | `native` |
| `for x in arr` | `for x in arr` | Same | `native` |
| `while` | `while` | Needs a visible exit condition (`GLT-W0601`) | `native` |
| `break`, `continue` | `break`, `continue` | Same | `native` |
| `a ? b : c` | `a ? b : c` | Same | `native` |
| `and`, `or`, `not` | `and`, `or`, `not` | Pine v6 evaluates lazily (the right side is not evaluated if the result is already known); Pine v5 evaluates both sides. Glot: lazy, so a stateful function on the right of `and`/`or` is treated as inside a branch (`GLT-E0201`); the converter hoists it out | `native` |
| `ta.crossover(a, b)`, `ta.crossunder(a, b)`, `ta.cross(a, b)` | `a crosses_over b`, `a crosses_under b`, `a crosses b` | True when `a[1] <= b[1] and a > b` | `native` |
| `runtime.error(msg)` | `log.error(msg)`; in `strategy`/`expert` also `risk.halt(msg)` to block new orders | Pine stops with a run-time error | `compat` |
| `log.info`, `log.warning`, `log.error` (v6) | `log.info`, `log.warn`, `log.error` | No effect on results (`ml-and-testing.md` §6.1) | `native` |
| Arithmetic operators `+ - * / %` | Same | `px * px` and a sum of prices not divided back (`high + low`) are error `GLT-E0801`; Pine allows them. Price averages (`(high + low) / 2`) and plain-number offsets (`close + 1`) are valid (decisions 1.72, 1.73) | `native` |
| `bar_index` | `bar_index` | Same | `native` |
| `last_bar_index`, `last_bar_time` | `last_bar_index` (built in, anti-look-ahead rule in `data-and-trading.md` §1.3); `last_bar_time` does not exist, use `time` on the bar where `bar_state.is_last` | Causes look-ahead (knowing the last bar), so Glot does not allow it in `strategy`; in `indicator` it can be provided | `compat` |

### 1.5 `request.*` and external data

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `request.security(sym, tf, expr, gaps, lookahead, ignore_invalid_symbol, currency, calc_bars_count)` | `data.series(sym, tf, lookahead = off)`; expressions computed on the returned fields (`ta.ema(h4.close, 50)`) | See example 2 in `conversion-examples.md`. `lookahead_on` is changed to `off` in `strategy`/`expert` (`GLT-E0101`); in `indicator` `lookahead = on` can be kept, with a "look-ahead" label (verify in conformance, decision 2.29). Using `lookahead_on` together with `[1]` (true no-look-ahead) is equivalent to `lookahead = off` | `native` |
| `request.security(..., expr)` with a complex expression (several series, stateful functions) | Rewrite the expression on the fields `h4.open`, `h4.high`... or a function applied to `data.series` | A Pine expression runs in the other timeframe's context; the converter replaces each series with the corresponding `data.series` field. For an expression that calls a stateful user function, the converter cannot rebuild it automatically, and the report asks for a rewrite on the fields of `data.series` | `native/compat` |
| `ticker.heikinashi(sym)` or other non-standard bars inside `request.security` | `ta.heikin_ashi(data.series(sym, tf))` (`ta.md` §6) | Converted with warning `GLT-W0205` (decision 1.13): non-standard bars are a known repaint source; a strategy on them does not place orders at real prices | `compat` |
| `gaps = barmerge.gaps_on` / `gaps_off` | `data.series` always keeps the old value until the higher-timeframe bar closes (like `gaps_off`) | `gaps_on` becomes `gaps = on` (inserts `na` on program bars that have no new higher-timeframe bar; `data-and-trading.md` §2.1) | `native` |
| `ignore_invalid_symbol = true` | If the symbol is not at the broker, `data.series` stops the session with `GLT-R0201`; check beforehand with `data.available(sym)` (`data-and-trading.md` §2.4) | Needs a choice | `compat` |
| `currency` (parameter of `security`) | None | Currency conversion: use a `TG:FX:...` pair series then multiply | `none` (`GLT-C0101`) |
| `request.security_lower_tf(sym, tf, expr, ignore_invalid_symbol, currency, ignore_invalid_timeframe, calc_bars_count)` | `data.intrabar(sym, lower_tf)` returns `array<Bars1>` of the closed lower-timeframe bars within the current bar (`data-and-trading.md` §2.2) | Pine returns an `array` of the expression's values within the bar; Glot returns an array of bars, and the expression is computed with `array.map` | `compat` |
| `request.currency_rate(from, to)` | `data.series("TG:FX:<from><to>", tf).close` | The rate comes from the currency pair; not a special `request` (to verify) | `native` |
| `request.financial(sym, financial_id, period, gaps, ignore_invalid_symbol)` | None | Company fundamentals | `none` (`GLT-C0102`) |
| `request.economic(country_code, field, gaps, ignore_invalid_symbol)` | None (planned: source `TG:ECON:...`) | Macroeconomic data | `none` (`GLT-C0102`) |
| `request.dividends(sym, field, gaps, lookahead, ignore_invalid_symbol, currency)` | None | Dividend data | `none` (`GLT-C0102`) |
| `request.earnings(sym, field, ...)` | None | Company earnings data | `none` (`GLT-C0102`) |
| `request.splits(sym, field, ...)` | None | Stock split data | `none` (`GLT-C0102`) |
| `request.seed(source, symbol, expression, ...)` | None | Data from TradingView's GitHub repository | `none` (`GLT-C0102`) |
| `request.quandl`, `request.footprint` (verify in conformance, decision 2.28) | None | External data or volume footprint data | `none` (`GLT-C0102`) |
| `ticker.new`, `ticker.modify`, `ticker.inherit`, `ticker.standard` | `symbol` / canonical symbol `TG:...` | Become symbol strings; `modify` changes session or adjustment: not supported (verify in conformance, decision 2.28) | `native/compat` |
| `ticker.renko`, `ticker.kagi`, `ticker.linebreak`, `ticker.pointfigure` | None | Non-time-based charts | `none` (`GLT-C0103`) |

### 1.6 `strategy.*`

The `reason` parameter of `trade.*` is mandatory for marketplace products (`GLT-E1002`): the converter takes it from Pine's `comment`, and if that is missing, generates it from the `id` and the order direction.

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `strategy.long`, `strategy.short` | `buy`, `sell` | Direction constants | `native` |
| `strategy.direction.long/short/all` | `compat.pine` blocks orders in the wrong direction (`risk` has no corresponding key; decision 1.12) | Pine `risk.allow_entry_in` | `compat` |
| `strategy.entry(id, direction, qty, limit, stop, oca_name, oca_type, comment, alert_message, disable_alert)` | `trade.buy(...)` / `trade.sell(...)` with `id`, `size`, `type = limit \| stop`, `price`, `reason = comment` | Position reversal as in the §0 table. With the same `id` when an order exists: Pine modifies the pending order; a same-direction entry is blocked when `pyramiding` is reached. At least `sl` is needed if using `risk_pct` | `native/compat` |
| `strategy.entry` with `limit` and `stop` together | `trade.buy(type = stop_limit, trigger = stop, price = limit)` (`data-and-trading.md` §4.2) | Stop-limit order; cannot be exported to TGS-13 v1.0 yet | `native` |
| `qty` omitted | Per `default_qty_*` in §1.2 | The "enter one contract" pattern (§5) | `native` |
| `oca_name`, `oca_type` (`strategy.oca.cancel/reduce/none`) | None | Group of mutually canceling orders | `none` (`GLT-C0401`) |
| `strategy.order(id, direction, qty, limit, stop, ...)` | `trade.buy` / `trade.sell` | Does not reverse a position, does not check `pyramiding`; adds to or subtracts from the `netting` position | `native` |
| `strategy.exit(id, from_entry, qty, qty_percent, profit, limit, loss, stop, trail_price, trail_points, trail_offset, oca_name, comment, ...)` | `sl`/`tp` in `trade.buy`/`sell`, or `trade.modify(id, sl, tp)` when set later | `profit`/`loss` are tick counts: `dist.points(n)`; `limit`/`stop` are prices: `level(x)`. `qty_percent` becomes `trade.close(id, fraction)` with a partial SL/TP. `strategy.exit` can be called again each bar to update; Glot uses `trade.modify` (v6 `strategy.exit` behavior: verify in conformance, decision 2.30) | `native` |
| `trail_price`, `trail_points`, `trail_offset` | `trailing = trail(dist = dist.points(trail_offset), start = dist.points(trail_points))` of `trade.buy/sell`; `trail_price` (activation price level) converts to `start` as a distance from the entry price (`data-and-trading.md` §4.6) | Pine slides the SL within the bar by tick; Glot moves it on closed bars in `strategy` (in `expert`, `on_tick` moves it per tick, batched once per second) | `native` |
| `strategy.close(id, comment, qty, qty_percent, immediately)` | `trade.close(id, fraction)`; `immediately = true` maps to `fill = pine, process_on_close = true` (decision 1.10) | `immediately = true` fills at the current bar's close when `process_on_close = true`; no longer raises `GLT-W0201` | `native` |
| `strategy.close_all(comment, immediately)` | `trade.close_all()` | Same (`immediately` as in the row above) | `native` |
| `strategy.cancel(id)` | `trade.cancel(id)` | Cancels a pending order | `native` |
| `strategy.cancel_all()` | `trade.cancel_all(reason = ...)` (`data-and-trading.md` §4.15) | Cancels every pending order | `native` |
| `strategy.position_size` | `position.size` and `position.side` | Pine: positive is long, negative is short. Glot `position.size` is an unsigned `qty`; the signed version is `position.signed_size` | `native/compat` |
| `strategy.position_avg_price` | `position.avg_price` | `na` when there is no position | `native` |
| `strategy.position_entry_name` | `position.id` | The `id` label of the entry order that opened the position | `native` |
| `strategy.opentrades` (count) | `positions.size()` (`data-and-trading.md` §5.2) | `netting` is always at most 1 position per symbol, but with several `id`s | `native` |
| `strategy.opentrades.entry_price(i)`, `.entry_time(i)`, `.entry_bar_index(i)`, `.entry_id(i)`, `.entry_comment(i)`, `.size(i)` | Fields of `Position` (`positions[i]`): `avg_price`, `open_time`, `bars_since_entry`, `id`, `reason`, `size` | Pine's `size` is signed | `native` |
| `strategy.opentrades.profit(i)`, `.profit_percent(i)`, `.commission(i)`, `.max_runup(i)`, `.max_drawdown(i)`, `.max_runup_percent(i)`, `.max_drawdown_percent(i)` | `pnl`, `commission`, `mfe`, `mae`, `mfe_pct`, `mae_pct`, `entry_bar_index` of `Position` (decision 1.57); `profit_percent` computed as `pnl` divided by entry value | Pine's `max_runup`/`max_drawdown` are the best/worst during the holding time: they correspond to MFE/MAE | `compat` |
| `strategy.closedtrades` (count) and `closedtrades.entry_*`, `.exit_price(i)`, `.exit_time(i)`, `.exit_bar_index(i)`, `.exit_id(i)`, `.exit_comment(i)`, `.profit(i)`, `.size(i)`... | `trades.closed` (`array<ClosedTrade>`: `entry_price`, `exit_price`, `entry_time`, `exit_time`, `entry_bar_index`, `exit_bar_index`, `exit_id`, `exit_reason`, `pnl`, `pnl_pct`, `mfe`, `mae`, `qty`...; `data-and-trading.md` §5.4, decision 1.57) | Pine keeps at most the latest 9,000 trades (verify in conformance, decision 2.28); Glot keeps per the memory limit | `native/compat` |
| `strategy.equity` | `account.equity` (`money`) | Pine computes from starting capital plus P&L; Glot from the real or simulated account | `native` |
| `strategy.netprofit` | `trades.stats.net_profit` (`data-and-trading.md` §5.5) | After costs | `native` |
| `strategy.grossprofit`, `strategy.grossloss` | `trades.stats.gross_profit`, `trades.stats.gross_loss` | `gross_loss` is a negative number | `native` |
| `strategy.openprofit` | `position.pnl` | Unrealized P&L | `native` |
| `strategy.initial_capital` | `account.initial_balance` | | `native` |
| `strategy.wintrades`, `losstrades`, `eventrades` | `trades.stats.wins`, `.losses`, `.breakeven` | | `native` |
| `strategy.max_drawdown`, `strategy.max_runup`, `strategy.avg_trade`, `strategy.avg_winning_trade`, `strategy.avg_losing_trade` | `trades.stats` fields `max_drawdown`, `max_runup`, `avg_trade`, `avg_win`, `avg_loss`; the `_percent` forms are `max_drawdown_pct`, `max_runup_pct`, `avg_trade_pct`, `avg_win_pct`, `avg_loss_pct`; `strategy.max_contracts_held_all/long/short` are `max_qty_held`, `max_qty_held_long`, `max_qty_held_short` (decision 1.57) | The report computes its own numbers (`ml-and-testing.md` §6.8) | `native` |
| `strategy.margin_liquidation_price` | None | Different margin model | `none` (`GLT-C0401`) |
| `strategy.account_currency` | `account.currency` | Same | `native` |
| `strategy.default_entry_qty(fill_price)` | None | Computes the default size: use `risk_pct`/`equity_pct` (to verify) | `none` (`GLT-C0401`) |
| `strategy.convert_to_account(v)`, `strategy.convert_to_symbol(v)` | `account.convert(m, to)` (`data-and-trading.md` §6.3) | | `native` |
| `strategy.risk.allow_entry_in(direction)` | `compat.pine` blocks orders in the wrong direction (`risk` has no corresponding key; lives in `compat.pine` only, decision 1.12) | | `compat` |
| `strategy.risk.max_cons_loss_days(count, alert_message)` | `risk { max_consecutive_losses = n }` (counts consecutive losing trades, not days; `compat.pine` counts losing days itself if needed) | | `compat` |
| `strategy.risk.max_drawdown(value, type, alert_message)` | `risk { max_drawdown = x% }` | Drawdown limit; the risk gate enforces it (`data-and-trading.md` §8.1) | `native` |
| `strategy.risk.max_intraday_filled_orders(count, alert_message)` | `risk { max_trades_per_day = count }` | Glot counts newly opened orders, Pine counts filled orders | `native` |
| `strategy.risk.max_intraday_loss(value, type, alert_message)` | `risk { max_daily_loss = x% }` | Built in per spec §9.5 | `native` |
| `strategy.risk.max_position_size(contracts)` | `compat.pine` blocks the size (lives in `compat.pine` only, decision 1.12); closest in `risk`: `max_open_positions`, `max_positions_per_symbol` (count positions, not size) | | `compat` |

### 1.7 Drawing and display

In a marketplace `strategy`/`expert`, drawing objects do not affect decisions. Pine's `transp` color converts as in §0.

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `plot(series, title, color, linewidth, style, trackprice, histbase, offset, join, editable, show_last, display, format, precision, force_overlay)` | `plot(series, "title", color = ..., ...)` | Negative `offset` (drawing backward) is forbidden in `strategy`/`expert` (`GLT-E0614`); in `indicator` it is kept with a "drawn backward" label; positive `offset` is always allowed | `native` |
| `plotshape(series, title, style, location, color, offset, text, textcolor, size, ...)` | `plotshape(cond, shape = ..., at = ..., ...)` | `shape.triangleup` becomes `triangle_up`; `location.belowbar` becomes `below_bar` | `native` |
| `plotchar`, `plotbar`, `plotcandle` | Same names (`data-and-trading.md` §11.3) | | `native` |
| `plotarrow` | `plotshape(cond, shape = arrow_up, ...)` and `arrow_down` | Pine draws the arrow by the sign of the series; Glot splits it into two `plotshape` calls by `x > 0` and `x < 0` | `native` |
| `hline(price, title, color, linestyle, linewidth, editable)` | `hline(price, ...)` | Same | `native` |
| `fill(plot1, plot2, color, ...)` | `fill(plot1, plot2, color = ...)` | Same | `native` |
| `bgcolor(color, offset, editable, show_last, title, display)` | `bgcolor(color, ...)` | | `native` |
| `barcolor(color, ...)` | `barcolor(color, ...)` | | `native` |
| `label.new(x, y, text, ...)` and `label.set_*`, `label.delete` | `label.new(...)`, `label.set_*`, `label.delete` (same names; the `draw.` prefix also works) | Limit of 500 objects (the oldest is deleted); `label.new` returns a handle of type `Label` | `native` |
| `line.new`, `line.set_*`, `line.delete` | `line.new(...)`, `line.set_*`, `line.delete` (same names) | | `native` |
| `box.new`, `box.set_*`, `box.delete` | `box.new(...)`, `box.set_*`, `box.delete` (same names) | | `native` |
| `table.new`, `table.cell`, `table.set_*`, `table.delete` | `table.new`, `table.cell`, `table.merge_cells`, `table.delete` (same names) | | `native` |
| `polyline.new` | `polyline.new(points, ...)` with `draw.point(x, y)` | | `native` |
| `linefill.new`, `set_color`, `get_line1`, `get_line2`, `delete` | `linefill.new(l1, l2, color)` and the same functions (`data-and-trading.md` §11.7, decision 1.55) | Same meaning | `native` |
| `label.all`, `line.all`, `box.all`, `polyline.all`, `linefill.all`, `table.all` | `label.all()`, ... (functions, decision 1.55) | A Pine variable becomes a call; the array is a copy | `native` |
| `chart.point.*` | `draw.point(x, y)` (`data-and-trading.md` §11.7) | Renamed to avoid clashing with `chart` (type `Bars`, `ta.md` §0.1) | `native` |
| `chart.is_standard` | `true` | Glot programs always run on standard time-based bars (decision 1.58) | `native` |
| `chart.is_heikinashi`, `chart.is_kagi`, `chart.is_linebreak`, `chart.is_pnf`, `chart.is_range`, `chart.is_renko` | `false` | Same reason; Heikin-Ashi values come from `ta.heikin_ashi` (decision 1.58) | `native` |
| `chart.fg_color`, `chart.bg_color` | `color.text`, `color.background` | Drawn in the viewer's theme; color functions read the dark-theme value (decision 1.59) | `native` |
| `chart.left_visible_bar_time`, `chart.right_visible_bar_time` | None | UI-dependent; would make results depend on the viewing window | `none` (`GLT-C0101`) |
| `color.new(c, transp)` | `color.with_alpha(c, a)` or `#RRGGBBAA` (`core.md` §6.2) | Opacity runs the other way: `a = 1 - transp / 100` (§0) | `native` |
| `color.rgb(r, g, b, transp)`, `color.from_gradient(...)`, `color.r/g/b/t(c)` | `color.rgb(...)`, `color.gradient(...)`, `color.r/g/b/a` (per `core.md`) | | `native` |
| `color.red`, `color.green`, `color.blue`... (named palette) | Brand palette: `color.up` (blue), `color.down` (orange); other named colors keep their hex code | Buy/up is blue and sell/down is orange per the brand; the converter does not automatically change `color.green` to `color.up` (it keeps the original color and suggests the change) | `native` |
| `display.*`, `format.*`, `size.*`, `location.*`, `shape.*`, `plot.style_*`, `hline.style_*`, `line.style_*`, `label.style_*`, `xloc.*`, `yloc.*`, `extend.*`, `position.*`, `text.align_*`, `font.family_*`, `scale.*` (display constants) | Corresponding `draw` constants (per `data-and-trading.md`) | Constants do not affect computation | `native` |
| `xloc.bar_time` | `xloc = bar_time` | | `native` |

### 1.8 `ta.*`

Every function keeps its name and parameter order; for details, formulas, and `[stateful]`/`[warmup]` see [ta.md](../ta.md). This table lists only the differences worth noting. Pine functions with a "length" must take a `simple int` (`GLT-E0212` if dynamic).

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `ta.sma`, `ta.ema`, `ta.wma`, `ta.rma`, `ta.hma`, `ta.vwma`, `ta.swma`, `ta.alma` | Same names in `ta` | `ta.ema` seeds with the SMA of the first `len` bars in both Pine and Glot (`style = pine`, default); MT5 seeds with the first price (`style = mt5`). `na` mid-series: Glot keeps the previous value, `compat.pine` reproduces Pine's way. Compare after `max(10·len, 500)` bars | `native` |
| `ta.rsi`, `ta.cci`, `ta.mfi`, `ta.cmo`, `ta.tsi`, `ta.wpr`, `ta.cog`, `ta.mom`, `ta.roc` | Same names | `ta.mom` is a difference (`src - src[n]`), `ta.roc` is a percentage | `native` |
| `ta.macd(src, fast, slow, signal)` | `ta.macd` | Returns `Macd` with `line`, `signal`, `hist` (`macd` renamed to `line`; `ta.md` §0.1) | `native` |
| `ta.stoch(src, high, low, len)` | `ta.stoch` | Pine returns raw %K (fast); smooth with `ta.sma` | `native` |
| `ta.atr`, `ta.tr` (variable and function), `ta.natr` | `ta.atr`, `ta.tr` | Pine `ta.atr` uses `rma` | `native` |
| `ta.bb`, `ta.bbw`, `ta.kc`, `ta.kcw`, `ta.dc` (v6; verify in conformance, decision 2.28) | `ta.bb`, `ta.bbw`, `ta.kc`, `ta.kcw`, `ta.dc` | `ta.bb`, `ta.kc`, `ta.dc` return `Bands` with `basis`, `upper`, `lower` (`ta.md` §4) | `native` |
| `ta.dmi`, `ta.adx` | `ta.dmi`, `ta.adx` | | `native` |
| `ta.supertrend`, `ta.sar` | `ta.supertrend`, `ta.sar` | | `native` |
| `ta.highest`, `ta.lowest`, `ta.highestbars`, `ta.lowestbars` | Same names | Glot `highestbars` returns a non-negative number (`0` is the current bar, `n` is `n` bars ago); Pine returns a non-positive number; `compat.pine` flips the sign | `native` |
| `ta.change`, `ta.cum`, `ta.rising`, `ta.falling`, `ta.barssince`, `ta.valuewhen` | Same names | `ta.barssince`, `ta.valuewhen` are stateful | `native` |
| `ta.stdev`, `ta.variance`, `ta.dev`, `ta.median`, `ta.mode`, `ta.range`, `ta.percentrank`, `ta.percentile_linear_interpolation`, `ta.percentile_nearest_rank`, `ta.correlation`, `ta.linreg` | Same names | `ta.stdev` divides by `n` (population) in both | `native` |
| `ta.pivothigh`, `ta.pivotlow` | `ta.pivothigh`, `ta.pivotlow` | Returned `rightbars` bars late (it needs the bars to the right): the value appears on a later bar; no look-ahead | `native` |
| `ta.pivot_point_levels(type, anchor, developing)` | `ta.pivots(kind, anchor)` returns `Pivots` (`ta.md` §6) | | `native` |
| `ta.vwap(src, anchor, stdev_mult)` | `ta.vwap` | Anchored by session | `native` |
| `ta.obv`, `ta.accdist`, `ta.iii`, `ta.nvi`, `ta.pvi`, `ta.wad`, `ta.wvad`, `ta.pvt` (variables) | Same names | Pine variables become cumulative series | `native` |
| `ta.crossover`, `ta.crossunder`, `ta.cross` | Operators `crosses_over`, `crosses_under`, `crosses` (§1.4); the function `ta.crossover` still exists | | `native` |
| `ta.max(src)`, `ta.min(src)` | `ta.max_all`, `ta.min_all` (`ta.md` Appendix B) | Extreme over the whole history up to the current bar | `native` |
| `ta.kcw`, `ta.tr(handle_na)` | Same names | Parameter `handle_na` | `native` |
| Indicators not in Pine but in Glot (`ta.ichimoku`) | `ta.ichimoku` | Used from MQL (§3) | `native` |

### 1.9 `math`, `str`, `array`, `map`, `matrix`

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `math.abs`, `max`, `min`, `round`, `floor`, `ceil`, `sqrt`, `pow`, `exp`, `log`, `log10`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sign`, `todegrees`, `toradians` | Same names in `math` | Pinned software libm, deterministic (§12) | `native` |
| `math.sum(src, len)`, `math.avg(a, b, ...)` | `ta.sum(src, len)`; `math.avg(a, b, ...)` | Pine's `math.sum` is a window function, so it belongs in `ta` (`ta.md` Appendix B); `px` cannot be summed (`GLT-E0801`), but `math.avg` of prices is `px` (decision 1.73) | `native` |
| `math.round(x, precision)` | `math.round(x, digits)` | Rounds half away from zero (decision 1.24); `round(x, digits)` uses the exact binary value and may differ from Pine on near-half cases (verify in conformance, decision 2.30) | `native` |
| `math.round_to_mintick(x)` | Not needed: order prices are `price` (§4.4) | For display prices use `price(x)` | `native` |
| `math.random(min, max, seed)` | `math.random_int(seed, lo, hi)`, or `lo + (hi - lo) * math.random(seed)` for `float` | Different sequence from Pine for the same seed; the report warns if the strategy depends on it | `compat` |
| `str.tostring(x, format)` | `str.format("{x:.2f}", ...)` or interpolation `"{x:.2f}"` | Formats differ: the Pine pattern `#.##` becomes `.2f` by the number of digits after the decimal point; `format.mintick` becomes `str.format_price(x)`; `format.percent` becomes `{x:%}` (`core.md` §4.4) | `native` |
| `str.tonumber`, `str.length`, `str.contains`, `str.startswith`, `str.endswith`, `str.pos`, `str.substring`, `str.replace`, `str.replace_all`, `str.split`, `str.lower`, `str.upper`, `str.trim`, `str.repeat`, `str.match` | `str.to_number`, `str.len`, `str.contains`, ... (names in `core.md`) | Names change to snake case (`tonumber` becomes `to_number`, `length` becomes `len`); `str.match` uses RE2 regular expressions (`core.md` §4.5); `startswith` becomes `starts_with`, `endswith` becomes `ends_with`, `pos` becomes `index_of` | `native` |
| `str.format(fmt, ...)`, `str.format_time(time, fmt, tz)` | `str.format`, string interpolation | Pine's `{0}` is kept (`str.format` accepts `{}` in order or `{n}` by 0-based index, `core.md` §4.4.4) | `native` |
| `array.new<T>(n, v)`, `array.from`, `array.push`, `pop`, `shift`, `unshift`, `insert`, `remove`, `get`, `set`, `size`, `clear`, `copy`, `slice`, `concat`, `sort`, `sort_indices`, `reverse`, `includes`, `indexof`, `lastindexof`, `binary_search`, `avg`, `sum`, `min`, `max`, `median`, `stdev`, `variance`, `fill`, `join`, `first`, `last`, `every`, `some` | `array<T>(...)` and methods of the same name (`core.md`) | Out-of-range index: `GLT-E0213` instead of Pine's run-time error. Name changes: `includes` becomes `contains`, `indexof` becomes `index_of`, `shift` becomes `remove(0)`, `unshift` becomes `insert(0, v)`, `sort_indices` becomes `sort_by`, `join` becomes `str.join`, `every`/`some` become `all(...)`/`any(...)`; `lastindexof` does not exist (`GLT-C0101`). `slice` returns a new array (not a view) and `concat` does not modify `a`: `compat.pine` adds an assignment step (`core.md` §7.3) | `native` |
| `map.new<K,V>()`, `put`, `get`, `contains`, `remove`, `keys`, `values`, `size`, `clear`, `copy`, `put_all` | `map<K, V>()` and the functions `map.set` (Pine `put`), `get`, `contains`, `remove`, `keys`, `values`, `size`, `clear`, `copy`, `set_all` (Pine `put_all`) (`core.md` §8) | `map.get` returns `na` for a missing key like Pine; only `m[k]` raises `GLT-E0215` | `native` |
| `matrix.new<T>(r, c, v)`, `get`, `set`, `rows`, `columns`, `mult`, `sum`, `diff`, `inv`, `transpose`, `det`, ... | `matrix.new(r, c, v)` and `matrix.get`, `set`, `rows`, `cols` (Pine `columns`), `mul` (Pine `mult`), `add` (Pine `sum`), `sub` (Pine `diff`), `inverse` (Pine `inv`), `transpose`, `det`, `solve` (`core.md` §9) | Wrong size: `GLT-E0216` | `native` |
| `matrix.add_row`, `add_col`, `remove_row`, `remove_col`, `swap_rows`, `swap_columns`, `copy`, `fill`, `reshape`, `reverse`, `submatrix`, `concat`, `sort`, `trace`, `pow`, `kron`, `rank`, `pinv`, `min`, `max`, `median`, `mode`, `is_*` | Same names (`swap_columns` becomes `swap_cols`) (`core.md` §9.1–9.3, decision 1.54) | `pinv` rejects a rank-deficient matrix (`GLT-E0211`); `sort` orders whole rows by one column | `native` |
| `matrix.eigenvalues(m)`, `matrix.eigenvectors(m)` | `matrix.eigen_sym(m).values`, `.vectors` (`core.md` §9.2) | Symmetric matrices only (`GLT-E0216` otherwise), the usual case (covariance, correlation); converted with `GLT-W0201` | `compat` |
| `matrix.elements_count(m)` | `matrix.rows(m) * matrix.cols(m)` | | `native` |

### 1.10 `barstate`, `syminfo`, `timeframe`, time, alerts

| Pine | Glot | Semantic difference | Use |
| --- | --- | --- | --- |
| `barstate.isfirst` | `bar_state.is_first` | | `native` |
| `barstate.islast`, `barstate.ishistory`, `barstate.isrealtime`, `barstate.isnew`, `barstate.isconfirmed`, `barstate.islastconfirmedhistory` | `bar_state.is_last`, `.is_history`, `.is_realtime`, `.is_new`, `.is_confirmed` (`data-and-trading.md` §1.2); `islastconfirmedhistory` has no equivalent; in `strategy`/`expert`, `is_last` is always `false` (decision 1.37; §1.3 there) | `calc_on = close`: `isconfirmed` is always true. Code that uses `barstate.islast` to draw indicators on the last bar causes repaint; `repaint_check` reports it | `compat` |
| `syminfo.tickerid`, `syminfo.ticker`, `syminfo.prefix`, `syminfo.root` | `symbol` (canonical symbol) and `symbol_info().id`, `.broker_name`, `.exchange` | Pine names (`BINANCE:BTCUSDT`) convert to the canonical symbol `TG:CR:BTCUSDT`; mapping by the TradeGlot catalog | `native` |
| `syminfo.mintick` | `symbol_info().tick_size` | | `native` |
| `syminfo.pointvalue` | `symbol_info().point_value` | | `native` |
| `syminfo.currency`, `syminfo.basecurrency` | `.currency_quote`, `.currency_base` of `symbol_info()` | | `native` |
| `syminfo.type`, `syminfo.description`, `syminfo.timezone`, `syminfo.session`, `syminfo.country`, `syminfo.volumetype`, `syminfo.mincontract` | `.asset_class`, `.description`, `.tz`, `.session`, `.volume_kind`, `.min_qty`; `syminfo.country` does not exist (`GLT-C0102`) | | `native` |
| `syminfo.sector`, `syminfo.industry`, `syminfo.employees`, `syminfo.shares_outstanding_float`, `syminfo.shares_outstanding_total`, `syminfo.target_price_*`, `syminfo.recommendations_*` | None | Company fundamentals | `none` (`GLT-C0102`) |
| `timeframe.period` | `timeframe` | Type `timeframe` | `native` |
| `timeframe.multiplier`, `isintraday`, `isdaily`, `isweekly`, `ismonthly`, `isdwm`, `isseconds` | `timeframe.is_intraday(tf)`, `.is_daily`, `.is_weekly`, `.is_monthly` (`core.md` §5.6); `isdwm` becomes `is_daily(tf) or is_weekly(tf) or is_monthly(tf)`; `multiplier` is computed from `timeframe.in_seconds`; `isseconds` does not exist (the smallest timeframe is `M1`) | | `native` |
| `timeframe.in_seconds(tf)`, `timeframe.from_seconds(s)` | `timeframe.in_seconds(tf)`, `timeframe.from_seconds(s)` (`core.md` §5.6) | | `native` |
| `timeframe.change(tf)` | `time.change(tf, tz)` (`core.md` §5.6; decision 1.9) | True on the first bar of the new period | `native` |
| `timeframe.main_period` | The program's `timeframe` | | `native` |
| `time`, `time_close`, `time_tradingday`, `timenow` | `time`, `time_close`, `timenow`; `time_tradingday` maps to `time.bucket(time, D1, tz)` (decision 1.13) | `timenow` is supplied by the VM (§12), not the system clock | `native` |
| `year`, `month`, `dayofmonth`, `hour`, `minute`, `second`, `weekofyear` and same-named functions with arguments | `time.year(t, tz)`, `time.month`, `time.day`, `time.hour`, `time.minute`, `time.second` | An explicit `tz` is required to earn the portability score | `native` |
| `dayofweek` and `dayofweek.sunday`...`saturday` | `time.dayofweek(t, tz)` | Pine: Sunday = 1, Saturday = 7. Glot follows ISO, Monday = 1 (`core.md` §5.3; decision 1.27); the converter converts constants by name (`dayofweek.sunday` becomes `time.sun`...) | `native` |
| `timestamp(year, month, day, hour, minute, second)` | `timestamp(y, m, d, h, mi, s, tz)` (`core.md` §5.4) | Pine defaults to the chart time zone; Glot needs `tz` | `native` |
| `time(timeframe, session, timezone)` | `in_session(s, t)` (`data-and-trading.md` §3.2) or `time.in_session(t, s)` | Pine returns `na` outside the session; `not na(time(...))` becomes `in_session(...)` | `native` |
| `session.regular`, `session.extended`, `session.ismarket`, `session.ispremarket`, `session.ispostmarket`, `session.isfirstbar`, `session.islastbar`, `session.isfirstbar_regular`, `session.islastbar_regular` | `symbol_info().session`, `in_session(...)`, `is_market_open()`, `session.bars_since_open(s)` (`data-and-trading.md` §3.2): `session.ismarket` becomes `is_market_open()`, `isfirstbar_regular` becomes `session.bars_since_open(symbol_info().session) == 0`; `islastbar` and `islastbar_regular` become `session.is_last_bar(symbol_info().session)`, `ispremarket` and `ispostmarket` become `session.is_premarket()` and `session.is_postmarket()` (decision 1.56); `session.regular` and `session.extended` (the session argument of `ticker.new`) are dropped, because Glot data is the regular session unless the source includes extended hours | Stocks have extended sessions; forex and crypto do not | `native/compat` |
| `calendar` functions by time zone | `time.*` with `tz` | | `native` |
| `alert(message, freq)` | `alert(message, freq)` | `alert.freq_once_per_bar` becomes `once_per_bar`; Glot sends to the app, webhook, Telegram (§15). No email | `native` |
| `alertcondition(condition, title, message)` | `alertcondition(condition, title, message)` (`data-and-trading.md` §10.2) | Same meaning: declares a condition for the UI; only in `indicator` (`GLT-E0705` elsewhere) | `native` |
| `plot` in `strategy` used for `alert` | Use `alert` | | `native` |

---
