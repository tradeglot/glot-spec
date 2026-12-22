# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 8. `risk` (block): the risk gate

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 8. `risk` (block): the risk gate

```glot
risk {
    max_daily_loss     = 3%
    max_weekly_loss    = 6%
    max_drawdown       = 15%
    max_open_positions = 2
    max_spread         = dist.price(0.5)
    trading_hours      = sess
    block_news         = news(impact = high, before = 15m, after = 15m)
    kill_switch        = { action: close_all, resume: next_day }
}
```

- Each program has **at most one** `risk` block at the top level, placed right after the opening declaration. Values are **constants** or `input` (known before running the first bar); they do not change per bar: `GLT-E0212`.
- The `risk` block is enforced by the **runtime's risk gate**, before an order reaches the broker. The program cannot bypass it, turn it off, or read it back to modify it (read-only through `risk.status`, 8.5).
- No `risk` block: the program **still** faces user and platform limits (8.3, 8.6), but loses portability points (spec §19).
- Every key is **optional**. A missing key means no limit from the program (user and platform limits still apply).
- The `risk` block belongs to `strategy`/`expert`. In an `indicator`: error `GLT-E0701`.

[reference: Pine v6 `strategy.risk.max_drawdown`, `strategy.risk.max_intraday_loss`, `strategy.risk.max_cons_loss_days`, `strategy.risk.allow_entry_in`, `strategy.risk.max_intraday_filled_orders`, `strategy.risk.max_position_size` · MQL5 has no equivalent block (hand-written in the EA); CTrade does not check risk]

### 8.1 List of keys

| Key | Type | Default | Meaning |
| --- | --- | --- | --- |
| `max_daily_loss` | `pct` or `money` | none | Maximum loss in **one day** relative to equity at the start of the day |
| `max_weekly_loss` | `pct` or `money` | none | Maximum loss in **one week** relative to equity at the start of the week |
| `max_drawdown` | `pct` or `money` | none | Maximum drawdown from the **equity peak** since the run session began (or since the re-enable after a kill switch, `resume`) |
| `max_open_positions` | `int` ≥ 1 | none | Maximum number of open positions, all symbols |
| `max_positions_per_symbol` | `int` ≥ 1 | none | Maximum number of open positions per symbol (hedging) |
| `max_portfolio_risk` | `pct` | none | Total open risk across the portfolio, relative to equity (8.2) |
| `max_trades_per_day` | `int` ≥ 1 | none | Maximum number of **order openings** per day (counts new opening orders; orders rejected afterward are not counted, only orders that reach the broker are counted) |
| `max_spread` | `float<dist>` or `pct` | none | Maximum spread when **opening** an order |
| `max_slippage` | `float<dist>` | none | Maximum slippage; the default for orders that do not state `max_slippage` (4.12) |
| `trading_hours` | `Session` | none | Allow **opening** orders only in this session |
| `block_news` | `NewsRule` | none | Do not open orders around major news (8.2) |
| `cooldown_after_loss` | `duration` | none | After an order **closes at a loss**, rest for this duration without opening new orders |
| `max_consecutive_losses` | `int` ≥ 1 | none | Maximum consecutive losing trades; once reached, blocks new entries until `resume` |
| `kill_switch` | `{ action, resume }` | `{ action: block_new, resume: manual }` | Behavior when a loss limit is reached (8.4) |
| `tz` | `string` | `"UTC"` | Time zone that defines "day" and "week" for loss limits |

Detailed definitions:

- **Day, week.** A day is 00:00–24:00 in `tz`; a week starts Monday 00:00 in `tz`. Default `UTC` (the broker server time is not used, for portability). The bot user can change `tz` (this is not a change of the risk values). (decision 1.44)
- **What `tz` covers** (decision 1.102). The default is `"UTC"` whatever the symbol, the account or the machine (not the exchange time zone and not the broker server time). `tz` defines only the day and the week of `max_daily_loss`, `max_weekly_loss`, `max_trades_per_day` and of `kill_switch.resume = next_day` / `next_week`. `trading_hours` uses its session's own time zone (§3), `block_news` and `cooldown_after_loss` compare absolute times, and a backtest report's daily returns use the report's time zone (`ml-and-testing.md` §6.8).
- **Gate time** (decision 1.94). The time-based checks read one moment per order, the gate time: in a bar run (the body of a `strategy`, an `on_bar` handler) the bar's open `time`, the same moment `in_session(s)` reads by default (§3.2), so `if in_session(sess)` in code and `trading_hours = sess` in the block agree; in `on_tick`, `on_timer` and `on_trade`, the event's `time`. `trading_hours` passes when the gate time is inside the session. `cooldown_after_loss` passes when the gate time is at or after the losing close's event time (`trade` §4.17) plus the duration. `block_news` in a bar run blocks when the news window overlaps the bar, `[time, time_close]`, because an order sent on that bar fills at or after `time_close`; in an event handler it blocks when the window contains the gate time. Backtests, paper and live trading use the same rule.
- **How loss is measured.** `loss_day = (equity at start of day - current equity) / equity at start of day`, **including unrealized profit and loss**; a position currently at a loss also counts. Deposits and withdrawals during the day are excluded from the calculation (adjusting `equity at start of day`). A `money` type compares against an absolute amount.
- **`max_drawdown`.** `(equity peak - current equity) / equity peak`. The peak starts with the equity at session start-up and only moves up.
- **`max_trades_per_day`.** Counted by `tz`. Closing, modifying, and cancelling orders are not counted. A pending order counts when **placed** (not when filled); a pending order that expires has still been counted.
- **`max_spread`.** Compared against `data.spread()` at the time of sending the order. No spread data: **block** (safe), `GLT-R1007` with `detail.spread = "na"`. Applies only to orders that open or increase a position. In a backtest the measured spread is the one the cost model applies at that moment (`ml-and-testing.md` §6.7): the bar's recorded spread with `spread.from_data`, otherwise its `fallback`, or the fixed or modeled value; with `costs.none` it is 0. A spread of 0 is a measured value, not missing data, and passes every `max_spread`; a backtest therefore never blocks with `detail.spread = "na"` (decision 1.101).
- **`trading_hours`.** Used for **opening** orders. It does not close orders when the hours end unless `close_at_end = true` is added in the block form `trading_hours = { session: sess, close_at_end: true }` (supported, decision 1.44).
- **`block_news(impact, before, after, currencies)`.** `impact`: `low` | `medium` | `high` (blocks from this level upward); `before`, `after`: `duration`; `currencies`: `auto` (default: the two currencies of the symbol, `currency_base` and `currency_quote`) or a list (`["USD", "EUR"]`). The news calendar is loaded by the runtime from TradeGlot's economic calendar source (third-party source; copyright rules per contract). Block window = `[news_time - before, news_time + after]`. **No news data** (source error, symbol has no calendar): treated as **news present** and new entries are blocked (safe), `GLT-R1003` with `detail.feed = "unavailable"` (decision 1.44). An already open position is not closed because of news. Backtest uses the historical news calendar if available; otherwise the report states "news not checked".
- **`cooldown_after_loss`.** Counted from the moment a trade closes at a loss (`pnl < 0`). A partial close at a loss also triggers it. Applies to the whole program (all symbols).
- **`max_consecutive_losses`.** A losing streak is broken by a winning or breakeven trade. Once the limit is reached: blocks opening new orders until `kill_switch.resume`; it does **not** close open positions unless `kill_switch.action = close_all`. It blocks entries only (decision 1.44).
- **`max_portfolio_risk`.** Total open risk: sum of the current risk of open positions + the risk of the new order. Risk per position = `size × max(0, d) × contract_size × fx` with `d = avg_price - sl` for a long and `d = sl - avg_price` for a short (to the **current** SL; an SL at breakeven or on the profit side gives zero risk, decision 1.93). The new order's risk uses its stop level the same way. A position (or the new order) with **no SL** counts its full **notional** as risk: `size × current price × contract_size × fx` (worst case, safe, independent of leverage; decision 1.80, which amends the margin rule of 1.44). The check is **inclusive**: an order passes when the total including it is at or below the limit; only a total above the limit is `GLT-R1010`.
- **`max_open_positions`, `max_positions_per_symbol`.** Do they also count unfilled pending orders? **No**: only open positions. A placed pending order is counted when it fills; to be stricter, the user can choose "count pending orders too" in settings (stricter is allowed). The default is positions only.

### 8.2 Constants and builders in the block

```
fn news(impact: NewsImpact = high, before: duration = 15m, after: duration = 15m,
        currencies: array<string> | auto = auto) -> NewsRule
```

Type `RiskKillSwitch`: `{ action: KillAction, resume: ResumeRule }`.
- `KillAction`: `block_new` (block new orders, keep open orders with SL/TP at the broker) | `close_all` (close every position, cancel pending orders, then block new orders).
- `ResumeRule`: `manual` (wait for the user to re-enable in the application) | `next_day` (end of the `tz` day) | `next_week` (end of the `tz` week) | `duration` (`4h`). `manual` is the default and the safest choice; reaching the `max_drawdown` limit **always** forces `manual`, regardless of the declaration, unless the user chooses otherwise (stricter is allowed: `manual` is always stricter).

### 8.3 Check order at the risk gate

Every order goes through the following steps **in exactly this order** (the 14-step order is normative; decision 1.44); **the first step that blocks is the step that records the reason**. An order that **opens or increases** a position goes through all of them; an order that **reduces** (close, `reduce_only`, cancel, moving SL in the risk-reducing direction) passes only step 1 (see below).

| Step | Check | Reason code |
| --- | --- | --- |
| 0 | **Parameter validity** (4.2–4.4, 4.10): type, min/max volume, price step, `stops_level` | `GLT-R2xxx` |
| 1 | **Mode and permission** (§12): live mode enabled and confirmed; AI/MCP does not call `trade.*` in live | `GLT-R3004` |
| 2 | **Kill switch / pause:** stopped because a limit was reached or the user pressed it | `GLT-R1001` |
| 3 | `trading_hours` | `GLT-R1002` |
| 4 | `block_news` | `GLT-R1003` |
| 5 | `cooldown_after_loss` | `GLT-R1004` |
| 6 | `max_consecutive_losses` | `GLT-R1005` |
| 7 | `max_trades_per_day` | `GLT-R1006` |
| 8 | `max_spread` | `GLT-R1007` |
| 9 | `max_open_positions`, `max_positions_per_symbol` | `GLT-R1008`, `GLT-R1009` |
| 10 | `max_portfolio_risk` (including the new order) | `GLT-R1010` |
| 11 | **Remaining loss budget:** `max_daily_loss`, `max_weekly_loss`, `max_drawdown`. If current loss + the new order's risk (to SL) exceeds the limit: block | `GLT-R1011`, `GLT-R1012`, `GLT-R1013` |
| 12 | **Slippage:** apply the effective `max_slippage` (not blocked here; applied at fill, 4.12) | `GLT-R1014` |
| 13 | **Margin:** `margin_free` is enough for the rounded volume | `GLT-R1015` |
| 14 | **Broker/platform limits:** account quotas, the application's hard limits (8.6) | `GLT-R3001`, `GLT-R3005` |

Additional rules:

1. A **fixed order** means the same input gives the same reason (deterministic, spec §12). Only **one** reason is recorded (the first that blocks), but the replay log records every step passed and which step would have blocked if the previous one let it through.
2. **Exit orders.** `trade.close`, `trade.close_all`, `trade.cancel`, `trade.cancel_all`, `reduce_only` orders, and a `trade.modify` that reduces risk (moving SL closer, lowering the volume of a pending order) are **always allowed**, even when the kill switch is on, outside trading hours, during major news, or with a wide spread. Blocking exit orders is dangerous.
   - A `trade.modify` that **increases risk** (widening SL, increasing the volume of a pending order): goes through steps 10 and 11.
3. **Users can only tighten.** The effective limit = the **strictest** of three layers: (a) the program's `risk` block, (b) the settings of the user running the bot in the application, (c) platform limits (8.6). A looser value at a lower layer is **ignored**, and the application does not let it be entered. How each key is compared:

| Key | Stricter means |
| --- | --- |
| `max_daily_loss`, `max_weekly_loss`, `max_drawdown`, `max_portfolio_risk`, `max_spread`, `max_slippage`, `max_open_positions`, `max_positions_per_symbol`, `max_trades_per_day`, `max_consecutive_losses` | A **smaller** value |
| `cooldown_after_loss` | **Longer** |
| `trading_hours` | The **intersection** of the two sessions (the user can only narrow) |
| `block_news` | Lower `impact` (blocks more news), **longer** `before`/`after`, union of `currencies` |
| `kill_switch.action` | `close_all` is stricter than `block_new` |
| `kill_switch.resume` | `manual` is stricter than `next_week`, which is stricter than `next_day`, which is stricter than `duration` |
| `tz` | Not compared; the user changes it freely, but changing to a zone that makes the day longer is treated as loosening (the application shows a warning) |

   A program cannot **loosen** a user's limit. A user adding a key that the program does not declare: valid (stricter than "none").
4. **Coded reasons.** Every block produces: `OrderResult { ok: false, reason: { code, text, detail } }`, one replay-log line, a `rejected` event for `on_trade` (9.4), and a line shown in the application ("Blocked by the risk gate: daily loss exceeded 3%"). `detail` holds the measured value and the limit, for example `{measured: "3.12%", limit: "3.00%", scope: "program"}` (`scope`: `program`, `user`, `platform`).
5. **A loss limit reached while an order is open.** If `max_daily_loss` is hit because of unrealized profit and loss (not because of a new order), the kill switch (8.4) is triggered and takes effect immediately on the next bar/tick.

### 8.4 Kill switch behavior

Triggered when one of three keys is reached: `max_daily_loss`, `max_weekly_loss`, `max_drawdown`; or `risk.halt(...)` (8.5); or the user presses the **Emergency stop** button in the application (always present, independent of code).

| `action` | Immediate action | Afterward |
| --- | --- | --- |
| `block_new` | Blocks every **opening/increasing** order (`GLT-R1001`). Open positions and pending orders stay; SL/TP at the broker remain in force. Closing and cancelling functions still run | Until `resume` |
| `close_all` | Closes every position (`exit_cause = kill_switch`, market, `max_slippage` is ignored: exit takes priority) and cancels every pending order; then blocks like `block_new` | Until `resume` |

- If closing fails (the broker rejects): retry every 1 second up to 10 times, then notify the user (push notification) and keep the block (provisional, decision 3.10).
- **Re-enable:** `manual` (the user presses "Resume" with confirmation), or when `resume` comes due. Re-enabling does not erase the loss history of the current period: if `max_daily_loss` is still exceeded on the same day, the kill switch trips again immediately. So `next_day` effectively means the following day.
- Backtests simulate the kill switch as in live (per bar/tick), and the report shows the number of triggers.

### 8.5 Reading risk status, `risk.halt`

```
fn risk.status() -> RiskStatus        // read-only
fn risk.halt(reason: string) -> OrderResult     // self-pause (stricter)
   [only: strategy, expert]
```

`RiskStatus`:

| Field | Type | Unit | Description |
| --- | --- | --- | --- |
| `halted` | `bool` | | New orders are currently blocked |
| `halt_code` | `string?` | | `GLT-R10xx` of the reason currently blocking |
| `daily_loss` | `float<pct>` | percent | Current daily loss (0 if in profit) |
| `weekly_loss` | `float<pct>` | percent | |
| `drawdown` | `float<pct>` | percent | |
| `trades_today` | `int` | trades | |
| `open_risk` | `float<pct>` | percent of equity | Total open risk (8.1) |
| `resume_at` | `time?` | ms UTC | Moment of automatic re-enable, `na` if `manual` |

- `risk.halt(reason)` switches to the stopped state (like the kill switch with `action = block_new`, `resume = manual`). It does not close orders. A program can only **tighten itself**, never loosen.
- A program has **no** function to remove or loosen a limit.

### 8.6 Platform limits (cannot be turned off)

Beyond the program's and the user's `risk` there is a platform layer: limits from the contract with the broker (§12), a hard block when the margin account is close to a margin call, and an emergency shutdown from TradeGlot's side when a safety incident is detected. These limits cannot be read or written from a program; only the reason `GLT-R3005` appears in results. Specific figures are outside the scope of this file.

---
