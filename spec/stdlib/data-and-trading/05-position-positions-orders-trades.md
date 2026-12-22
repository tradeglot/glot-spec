# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 5. `position`, `positions`, `orders`, `trades`

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 5. `position`, `positions`, `orders`, `trades`

All **read-only**. State at the VM's current moment; never contains future values.

### 5.1 The `Position` type

| Field | Type | Unit | Description | [reference] |
| --- | --- | --- | --- | --- |
| `id` | `string` | | The `id` label of the entry order (or an auto-assigned `"g-…"`). Hedging: unique per position | MQL5 `POSITION_IDENTIFIER` |
| `position_key` | `string` | | TGS-13 key (`pos_…`) | TGS-13 `position_key` |
| `symbol` | `symbol` | | Canonical symbol | `POSITION_SYMBOL` |
| `side` | `Side` | | `buy` or `sell` (`long`/`short` are read aliases) | `POSITION_TYPE` |
| `size` | `qty` | `qty` | Volume currently remaining, always positive | `POSITION_VOLUME`, Pine `strategy.position_size` (signed) |
| `avg_price` | `price` | price | Weighted average entry price | `POSITION_PRICE_OPEN`, Pine `strategy.position_avg_price` |
| `open_time` | `time` | ms UTC | First fill time | `POSITION_TIME_MSC` |
| `pnl` | `money` | account currency | **Unrealized** profit or loss at the current bid/ask, net of fees already charged and swap, before the closing fee | `POSITION_PROFIT` |
| `pnl_r` | `float?` | multiple of R | `pnl / initial_risk`; `na` if there was no initial SL | Pine: none |
| `sl` | `price?` | price | Current SL; `na` if none | `POSITION_SL` |
| `tp` | `price?` | price | Current TP (the farthest remaining level); `na` if none | `POSITION_TP` |
| `tp_levels` | `array<TpState>` | | Remaining TP levels: `{target: price, qty: qty}` | |
| `initial_sl` | `price?` | price | SL at entry | |
| `initial_risk` | `money?` | money | Risk at entry: `initial_size × |avg_price - initial_sl| × contract_size × fx` | |
| `swap` | `money` | money | Accumulated overnight fee | `POSITION_SWAP` |
| `commission` | `money` | money | Fees paid | `POSITION_COMMISSION` |
| `bars_since_entry` | `int` | bars | 0 on the bar where the entry order filled; increases by 1 per program bar | Pine: computed by hand |
| `reason` | `string` | | `reason` of the entry order | |
| `tag` | `string?` | | `tag` of the entry order | `POSITION_COMMENT` |
| `margin` | `money` | money | Margin currently used for the position | |
| `mfe` | `money` | money | Largest unrealized profit from open until now (same meaning as `ClosedTrade.mfe`). Added for `compat.pine` | Pine `strategy.opentrades.max_runup` |
| `mae` | `money` | money | Largest unrealized loss from open until now, a positive number (same meaning as `ClosedTrade.mae`). Added for `compat.pine` | Pine `strategy.opentrades.max_drawdown` |
| `mfe_pct`, `mae_pct` | `float<pct>` | percent | `mfe`, `mae` relative to the entry value `size × avg_price × contract_size × fx` (decision 1.57) | Pine `strategy.opentrades.max_runup_percent`, `max_drawdown_percent` |
| `entry_bar_index` | `int` | bar index | `bar_index` of the bar where the entry filled (decision 1.57) | Pine `strategy.opentrades.entry_bar_index` |

### 5.2 `position` (the symbol's combined position) and `positions`

```
position: Position      // aggregate for the running symbol
fn position(symbol: symbol) -> Position
positions: array<Position>              // every open position, all symbols, by increasing open time
fn positions.get(id: string) -> Position?
fn positions.by_symbol(symbol: symbol) -> array<Position>
```

- **Netting:** `position` is the symbol's only position. No position: `size = 0`, `side` = `flat`, every other field `na` (except `pnl = 0`).
- **Hedging:** `position` is the **net aggregate** of that symbol's positions: `side` follows the net direction, `size = |total buy - total sell|`, `avg_price` is the weighted average price of the net side, `pnl` sums the profit or loss of **all** positions of the symbol, `id = na`. For detail use `positions.by_symbol(s)`.
- `position.count: int` is the number of positions of the symbol (0 or 1 with netting).
- `position.signed_size: qty` is signed: positive for buy, negative for sell. Same as Pine `strategy.position_size`.
- `position.side` has an extra value `flat` (an abbreviated `Side?`: type `PosSide = buy | sell | flat`). Compare with: `position.side == buy`.
- Inside an `each s in universe` block, `position(s)` takes the symbol; `position` with no argument is the main chart symbol.

```glot
if position.size == 0 and long_signal {
    trade.buy(size = risk_pct(1%), sl = dist.atr(14, 1.5), id = "pb", reason = "pullback_long")
}
if position.size > 0 and position.bars_since_entry >= 20 {
    trade.close("pb", reason = "time_exit")
}
```

[reference: Pine v6 `strategy.position_size`, `strategy.position_avg_price`, `strategy.opentrades.*` · MQL5 `PositionSelect`, `PositionGetDouble/Integer/String`, `PositionsTotal`]

### 5.3 The `Order` type and `orders`

Pending orders not yet filled (or partially filled):

| Field | Type | Unit | Description |
| --- | --- | --- | --- |
| `order_id` | `string` | | ID issued by the runtime |
| `id` | `string` | | Label set by the program |
| `symbol` | `symbol` | | |
| `side` | `Side` | | |
| `type` | `OrderType` | | `limit`, `stop`, `stop_limit` |
| `size` | `qty` | `qty` | Computed volume |
| `filled` | `qty` | `qty` | Part already filled |
| `price` | `price` | price | Order price |
| `trigger` | `price?` | price | Trigger price (`stop_limit`) |
| `triggered` | `bool` | | `stop_limit` only: `true` once `trigger` was reached and the order works as a `limit` (decision 1.60); `false` for other types |
| `sl`, `tp` | `price?` | price | Levels converted to price at placement (if distances were used, computed from `price`) |
| `expiry` | `time?` | ms UTC | Expiry moment, `na` for `gtc` |
| `oco` | `string?` | | |
| `created` | `time` | ms UTC | |
| `tag`, `reason` | `string?` | | |
| `state` | `OrderState` | | `pending`, `partial` |

```
orders: array<Order>
fn orders.get(id: string) -> Order?
fn orders.by_symbol(symbol: symbol) -> array<Order>
fn orders.count(symbol: symbol? = na) -> int
```

`orders` is a snapshot taken when the program body or `on_*` handler starts; an order placed, changed or cancelled during the run shows the change in the next run (`trade` §4.18). Orders are listed by increasing `order_id`.

[reference: Pine `strategy.order`/`strategy.cancel` (no pending-order list) · MQL5 `OrdersTotal`, `OrderGetTicket`, `OrderGetDouble/Integer/String`]

### 5.4 Closed-order history `trades.closed`

```
trades.closed: array<ClosedTrade>        // oldest first, newest last; count: trades.closed.size()
fn trades.last_closed() -> ClosedTrade?   // na if none yet
fn trades.closed_since(t: time) -> array<ClosedTrade>
```

`ClosedTrade` is the **only closed-trade record type** in Glot; `TradeRec` no longer exists, and `run(...).trades` in `ml-and-testing.md` returns `array<ClosedTrade>` (decision 1.7).

| Field | Type | Unit | Description |
| --- | --- | --- | --- |
| `id`, `position_key`, `symbol` | | | Same as `Position` |
| `side` | `Side` | | `buy` or `sell` |
| `qty` | `qty` | `qty` | Closed volume |
| `entry_price`, `exit_price` | `price` | price | |
| `entry_time`, `exit_time` | `time` | ms UTC | |
| `sl`, `tp` | `price?` | price | SL and TP in force at close; `na` if none |
| `pnl` | `money` | money | **Realized**, after fees and swap; the exact sum of the trade's amounts, each rounded once to the account currency's minor unit when booked (decision 1.124) |
| `pnl_r` | `float?` | multiple of R | |
| `commission`, `swap` | `money` | money | |
| `mae`, `mfe` | `money` | money | Largest loss / largest profit while open |
| `pnl_pct`, `mae_pct`, `mfe_pct` | `float<pct>` | percent | `pnl`, `mae`, `mfe` relative to the entry value `qty × entry_price × contract_size × fx` (decision 1.57) |
| `entry_bar_index`, `exit_bar_index` | `int` | bar index | `bar_index` of the bars where the entry and the exit filled (decision 1.57) |
| `exit_id` | `string?` | | `id` of the order that closed it (`trade.close(id = ...)`, an SL or TP gives the position's `id`); `na` for `end_of_data` (decision 1.57) |
| `bars_held` | `int` | bars | |
| `exit_cause` | `ExitCause` | | `sl`, `tp`, `trailing`, `manual`, `reverse`, `risk`, `kill_switch`, `margin_call`, `end_of_data` |
| `reason`, `exit_reason`, `tag` | `string?` | | Entry reason, exit reason (from `trade.close`), label |

- Each partial close produces **one** separate `ClosedTrade` for the closed part (like Pine `closedtrades`).
- Trades that close at the same moment (several exits at one path point, a `close_all`, `end_of_data`) are listed by entry time, then by the order in which the entries filled (decisions 1.106, 1.117).
- Memory: at most the 10,000 most recent trades are kept in the VM, at every resource level (the limit decides what a program can read, so it must not depend on the level, spec §13); older trades remain in the replay log and the cumulative `trades.stats` statistics still count them fully (decision 3.9).

[reference: Pine `strategy.closedtrades.profit(i)`, `.entry_price`, `.exit_price`, `.entry_time`, `.exit_time`, `.size`, `.entry_bar_index`, `.exit_bar_index`, `.exit_id`, `.max_runup`, `.max_drawdown`, `.profit_percent` · MQL5 `HistorySelect`, `HistoryDealGetDouble/Integer`, `HistoryOrderGet*`]

### 5.5 Quick statistics `trades.stats`

```
trades.stats: Stats                                      // from the start of the run until now
fn trades.stats_since(t: time) -> Stats                 // since moment t
fn trades.stats_window(window: duration) -> Stats        // sliding window: 30d, 7d, ...
fn trades.stats_by(tag: string) -> Stats                 // by tag
   [stateful: cumulative update, constant complexity per closed trade]
```

`Stats`:

| Field | Type | Unit | Description |
| --- | --- | --- | --- |
| `count` | `int` | trades | Number of closed trades |
| `wins`, `losses`, `breakeven` | `int` | | Profit, loss, breakeven (`pnl == 0`) |
| `win_rate` | `float<pct>?` | percent | `wins / count`; `na` when `count = 0`. Breakeven trades count in the denominator |
| `net_profit` | `money` | money | Sum of realized `pnl` (after fees, swap); exact, no second rounding (decision 1.124) |
| `gross_profit`, `gross_loss` | `money` | money | Total profit, total loss (loss is negative) |
| `profit_factor` | `float?` | unitless number | `gross_profit / |gross_loss|`; `na` when there is no loss yet |
| `avg_win`, `avg_loss` | `money?` | money | |
| `avg_r` | `float?` | multiple of R | Average `pnl_r` (skipping trades with no R) |
| `expectancy` | `money?` | money | Expectancy per trade |
| `max_drawdown` | `money` | money | Largest equity drawdown from the equity peak (equity, including unrealized profit and loss) since the start of the run, a positive number |
| `max_drawdown_pct` | `float<pct>` | percent | Same as above, relative to the peak |
| `max_consecutive_losses` | `int` | | Longest losing streak |
| `consecutive_losses` | `int` | | Current losing streak |
| `avg_bars_held` | `float?` | bars | |
| `avg_trade` | `money?` | money | `net_profit / count`; `na` when `count = 0` (decision 1.57) |
| `avg_trade_pct`, `avg_win_pct`, `avg_loss_pct` | `float<pct>?` | percent | Average `pnl_pct` of all, winning and losing trades (decision 1.57) |
| `max_runup`, `max_runup_pct` | `money`, `float<pct>` | money, percent | Largest equity rise from an equity trough, the mirror of `max_drawdown` (decision 1.57) |
| `max_qty_held`, `max_qty_held_long`, `max_qty_held_short` | `qty` | `qty` | Largest open volume (net, long, short) seen since the start of the run (decision 1.57) |

- `max_drawdown` is computed on the per-bar equity curve (not per tick), so in live runs it can be slightly smaller than the broker's figure.
- These numbers are for the **strategy to read** (for example, reducing size after a losing streak). The official backtest report computes them separately, including out-of-sample (spec §18).
- Statistics are not merged across sessions: each session starts from 0, unless restored from a checkpoint (§9.5).

```glot
let risk_pct_now = trades.stats.consecutive_losses >= 3 ? 0.5% : 1%
trade.buy(size = risk_pct(risk_pct_now), sl = dist.atr(14, 1.5), reason = "scaled_long")
```

[reference: Pine v6 `strategy.netprofit`, `strategy.grossprofit`, `strategy.grossloss`, `strategy.wintrades`, `strategy.losstrades`, `strategy.max_drawdown`, `strategy.max_runup`, `strategy.avg_trade_percent`, `strategy.max_contracts_held_all` · MQL5 `TesterStatistics(STAT_*)`, `HistoryDealsTotal`]

### 5.6 `trade.events` (for `strategy`)

```
trade.events: array<TradeEvent>        // events that arrived since the program body last ran
```

A `strategy` has no `on_*` blocks, so read `trade.events` on each bar to learn which order just filled, just hit SL, and so on. The `TradeEvent` type is described in 9.4. Empty if nothing is new. An `expert` can use both. Events are in the order they happened: path order within a bar (`trade` §4.17), then increasing `order_id` (decision 1.65).

---
