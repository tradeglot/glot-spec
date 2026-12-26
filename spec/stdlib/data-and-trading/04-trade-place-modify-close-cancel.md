# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 4. `trade`: place, modify, close, cancel orders

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 4. `trade`: place, modify, close, cancel orders

Only `strategy` and `expert` may call `trade.*`. An `indicator` calling it is error `GLT-E0701`. Every order passes through the **risk gate** (§8) before reaching the broker; the program cannot bypass it.

### 4.1 The `OrderResult` result

Every `trade.*` function returns:

```
struct OrderResult {
    ok:       bool        // true = the order passed checks and was sent (or queued to wait for a fill)
    order_id: string?     // order ID issued by the runtime, for example "ord_01JD…"; na when ok = false
    reason:   Reason?     // na when ok = true; present when rejected
}
struct Reason { code: string, text: string, detail: map<string, string> }
```

- `ok = true` does **not** mean the order has filled. The fill arrives later: in an `expert` through `on_trade(ev)`, in a `strategy` through `trade.events` (§5.6) and `position`/`orders` on the next bar.
- When rejected, `reason.code` is a `GLT-Rxxxx` code (Appendix A), `reason.text` is human-readable text, and `reason.detail` holds figures (computed quantity, limit, measured value). Every rejection is written to the replay log (spec §17) with a variable snapshot; the program does **not** need to log it itself.
- The `reason` of `OrderResult` is the **rejection reason**. The `reason` parameter of `trade.buy` (4.2) is the **entry reason** written by the program. They are two different things.
- It does not throw: rejection is a normal result. The program checks `ok` if it needs to branch.
- In a `strategy` (bar-driven), market orders fill at the level of the `fill` model (spec §9.4): `pine` = next bar's open price; `mt5` = next tick. Live trading always fills per the broker.
- The runtime never auto-retries a broker rejection (`GLT-R3002`, `GLT-R3003`); it raises `on_trade` with `kind = rejected` and the program decides. Transport errors before the broker answers are retried once within `max_slippage` time (decision 1.11, Appendix A.2).

### 4.2 `trade.order`: the general order

```
fn trade.order(
    side:         Side,                       // buy | sell
    size:         Size,                       // risk_pct(x) | equity_pct(x) | lots(x) | notional(m)
    type:         OrderType = market,         // market | limit | stop | stop_limit
    price:        price? = na,                // required for limit, stop, stop_limit
    trigger:      price? = na,                // stop_limit only: trigger price; price is the limit price after triggering
    sl:           StopSpec? = na,             // dist.* | level(x)
    tp:           TpSpec? = na,               // dist.* | level(x) | [TpLevel ...]
    trailing:     Trail? = na,                // trail(...), or dist.* shorthand
    break_even:   BreakEven? = na,            // be(...)
    expiry:       Expiry = gtc,               // gtc | day | duration | until(time)
    id:           string? = na,               // label set by the program
    oco:          string? = na,               // OCO group (4.9)
    reduce_only:  bool = false,
    max_slippage: float<dist>? = na,          // dist.* or a dist expression
    reason:       string,                     // reason code, snake_case, at most 48 characters
    tag:          string? = na,               // internal label, at most 32 characters
    symbol:       symbol = symbol,
    round:        RoundMode = nearest,        // nearest | toward_safety
    oversize:     OversizeMode = reject       // reject | cap | split
) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: open] [mode: live blocked for AI]
   [reference: Pine v6 strategy.order / strategy.entry / strategy.exit(stop, limit, trail_*) · MQL5 CTrade::Buy/Sell/BuyLimit/SellLimit/BuyStop/SellStop/OrderOpen, MqlTradeRequest, OrderSend]
```

`trade.buy(...)` and `trade.sell(...)` are shorthand for `trade.order(side = buy, ...)` and `side = sell`, with the same remaining parameters.

```
fn trade.buy(size, type = market, price = na, trigger = na, sl = na, tp = na, trailing = na,
             break_even = na, expiry = gtc, id = na, oco = na, reduce_only = false,
             max_slippage = na, reason, tag = na, symbol = symbol, round = nearest,
             oversize = reject) -> OrderResult
fn trade.sell(...)   // same parameters
```

Parameter table:

| Parameter | Type | Required | Notes |
| --- | --- | --- | --- |
| `size` | `Size` | Yes | §4.3 |
| `sl` | `StopSpec?` | Yes if `size = risk_pct` (`GLT-E0301`) | §4.4 |
| `tp` | `TpSpec?` | No | §4.4, 4.5 |
| `trailing` | `Trail?` | No | §4.6 |
| `break_even` | `BreakEven?` | No | §4.7 |
| `type` | `OrderType` | No | `market` (default) |
| `price` | `price?` | Yes for `limit`, `stop`, `stop_limit` | Level price; rounded to the price step (4.10) |
| `trigger` | `price?` | Yes for `stop_limit` | Trigger price |
| `expiry` | `Expiry` | No | Meaningful only for pending orders (4.8) |
| `id` | `string?` | No | If omitted, the runtime assigns `"g-<sequence number>"` deterministically |
| `oco` | `string?` | No | §4.9 |
| `reduce_only` | `bool` | No | `true`: the order only reduces or closes a position, and never opens a new one or reverses (4.11) |
| `max_slippage` | `float<dist>?` | Recommended | §4.12; if missing, taken from `risk.max_slippage`; if both are missing on any order: portability score deduction (15 points, spec §19, decision 1.78) |
| `reason` | `string` | **Yes** for `strategy` and `expert` listed on the marketplace | Missing: compile error `GLT-E1002` in a marketplace product; in a personal build it runs and records `"(no reason given)"` |
| `tag` | `string?` | No | Not exported to TGS-13 |
| `round` | `RoundMode` | No | §4.10 |
| `oversize` | `OversizeMode` | No | §4.10: `reject` (default), `cap`, `split` (decision 1.42) |

Type conditions:

- `type = market` with `price` or `trigger` passed: error `GLT-E0311`. The literal `na` is not a value here: `price = na` or `trigger = na` on a market order is allowed and means the same as leaving the argument out (decision 1.109). `type = limit` or `stop` missing `price`: error `GLT-E0312`. `type = stop_limit` missing `trigger` or `price`: `GLT-E0312`. A `price` or `trigger` given as the literal `na` counts as missing.
- When these are checked (decision 1.110): if `type` is a literal (or left out), `GLT-E0311` and `GLT-E0312` are compile errors. If `type` is computed (`type = use_limit ? limit : market`), the check runs when the call runs: a market order whose `price` or `trigger` is not `na`, or a pending order whose `price` (or `trigger` for `stop_limit`) is `na`, is a run-time error with the same code; the order is not placed and the current event stops.
- Price direction: a `buy limit` order must be below the current ask; `buy stop` above the ask; `sell limit` above the bid; `sell stop` below the bid. Wrong direction: `GLT-R2106` (the order type is not changed automatically).
- With `stop_limit`: the runtime checks that `trigger` is on the correct side as for a `stop` order and sends `price` (the limit) as given; the relation between `price` and `trigger` follows the broker's rule, checked before sending (decision 1.42).

### 4.3 Volume `Size`

Four kinds, built with functions:

```
fn risk_pct(x: float<pct>) -> Size       // % of equity lost if SL is hit. sl required
fn equity_pct(x: float<pct>) -> Size     // % of equity as notional value
fn notional(m: money) -> Size            // fixed notional value, in account currency
fn lots(x: float) -> Size                // raw volume, in the symbol's qty
```

| Kind | Volume formula `q` (before rounding) | TGS-13 `size.mode` | Portable |
| --- | --- | --- | --- |
| `risk_pct(p)` | `q = (equity × p) / (sl_dist × contract_size × fx)` | `risk_pct` | Yes |
| `equity_pct(p)` | `q = (equity × p) / (entry × contract_size × fx)` | `equity_pct` | Yes |
| `notional(m)` | `q = m / (entry × contract_size × fx)` | not exported in TGS-13 1.0 (TGS-13 has no notional sizing) | Yes |
| `lots(x)` | `q = x` | not exported; warning `GLT-W0301` | No |

Where:

- `equity` is `account.equity` **at the time of placing the order** (not `balance`), in account currency.
- `sl_dist` is the distance from the expected entry price to SL, in price terms. For `level(x)`, `sl_dist = |entry - x|`. A market order takes `entry` as the ask (buy) or bid (sell) at calculation time; a pending order takes `price`.
- `fx` is the conversion factor from the symbol's profit currency (`currency_profit`) to the account currency, at the reference price (6.4). Same currency: `fx = 1`.
- `contract_size` comes from `symbol_info`.
- `risk_pct` does **not** account for fees, slippage, or spread differences. Real deviation is covered by `max_slippage` and broker fees. The actual risk amount is stored in `position.initial_risk` after the fill.
- `lots(x)` is the symbol's number of `qty`: lots for forex/CFD, contracts for futures, coins for crypto, shares for equities.
- `risk_pct` and `equity_pct` take a percentage. A plain number would be a ratio (`1.0` = 100% of equity), so a numeric literal, an unlabeled `input` or any other unitless number is `GLT-E0801` (decision 1.131). Write `1%`, declare the input as `1%`, or multiply a percent number by `1%`.
- `risk_pct` where `sl` is `na` at run time (expression lacks enough bars): rejected with `GLT-R2104`.

```glot
trade.buy(size = risk_pct(1%), sl = dist.atr(14, 1.5), reason = "pullback_long")
// Equity 10,000 USD, XAUUSD, ATR 5.20, sl_dist = 7.80, contract_size = 100, fx = 1:
// q = (10,000 × 0.01) / (7.80 × 100) = 0.1282 -> rounded down to 0.12 lot
```

### 4.4 `sl` and `tp`: a single level

`sl` and `tp` accept two forms:

| Form | How it is computed | Rounding |
| --- | --- | --- |
| Distance (`dist.price`, `dist.points`, `dist.pips`, `dist.atr`, `dist.pct_of_price`, `dist.r`, or an expression labeled `dist`) | Computed from the **actual fill price** (or the `price` of a pending order once filled), so it is correct at every broker even when prices differ | To the price step, 4.10 |
| `level(x)` | Absolute price level | To the price step |

- Direction is inferred: for a buy, SL is below the entry price and TP above; for a sell, the opposite. Distances are always positive. An absolute level on the wrong side (buy SL above the entry price): `GLT-R2106`.
- A distance smaller than the symbol's `stops_level`: `GLT-R2105` (it is not widened automatically).
- **Reference prices for `stops_level` and `freeze_level`** (as MT5; decision 1.100). The SL and TP of a buy position are measured from `bid`, those of a sell position from `ask` (the price each one closes at). A pending order's own price is measured from the price that triggers it (4.17): `ask` for buy `limit` and buy `stop`, `bid` for sell `limit` and sell `stop`; a `stop_limit` measures `trigger` the same way before it triggers and `price` after. The SL and TP attached to a pending order are measured from that order's `price`. A level passes `stops_level` when its distance is at or above it. A level whose distance is at or below `freeze_level` is frozen and cannot be modified or cancelled (4.13, 4.15); a `freeze_level` of 0 freezes nothing (decision 1.126).
- `tp` of kind `dist.r(n)` (or shorthand `r(n)`) needs an `sl` in the same order; without `sl`: `GLT-E0313`.
- Market order: distance-based SL/TP are **recomputed from the fill price** and then sent to the broker (in the same order if the broker allows, or in a modify order right after the fill when the broker does not allow attaching). The time between those two steps is the risk window; the runtime records it and `risk.max_slippage` applies.

### 4.5 Multiple `tp` levels with take-profit percentages

```
tp = [ r(1) @ 50%, r(2) @ 50% ]
```

`x @ p` pairs a level (`dist.*` or `level(...)`) with the percentage of the **initial volume** closed at that level. Type `TpLevel { target: StopSpec, fraction: float<pct> }`.

Rules:

1. The sum of `fraction` ≤ 100%. Equal to 100%: everything closes at the last level. Under 100%: the remainder has **no TP** and keeps `sl`, `trailing`, `break_even`.
2. At most 5 levels. Levels are in order of increasing distance from the entry price; wrong order: `GLT-E0314`.
3. The quantity at each level is rounded down per `qty_step`; the last level takes the remainder so the total matches the real volume. A level computed smaller than `min_qty` is **merged into the next level** (and logged); it is never rounded up.
4. If the total volume is only one `min_qty`: all levels merge into the last level. `ok` is still `true` and `reason` is empty; the merge is recorded only in the replay log.
5. A level hit is a `tp_hit` event with the level index (`ev.tp_index`, `ev.qty_remaining`).
6. **TGS-13:** an `open` message carries a single `take_profit`. With multiple levels, the `open` message carries the **last** level (the farthest), and each intermediate level, when hit, emits a `close` message with `size.mode = "fraction"` and a `reason_code` ending in `_tp1`, `_tp2`. This is emitted from the runtime (not from the broker), so followers see a small delay on intermediate levels.

```glot
trade.buy(
    size = risk_pct(1%), sl = dist.atr(14, 1.5),
    tp = [ r(1) @ 50%, r(2) @ 50% ],
    break_even = be(at = tp_hit(1)),
    reason = "breakout_long"
)
```

### 4.6 `trailing`: trailing SL

```
fn trail(
    dist:  float<dist>? = na,        // fixed distance between price and SL
    follow: series<float<px>>? = na, // or SL follows a series (for example a supertrend line)
    start: StopSpec = dist.price(0), // starts trailing only after profit reaches this level; dist.* or r(n)
    step:  float<dist>? = na         // moves SL only when it can move by at least this step
) -> Trail
```

- Either `dist` or `follow`, not both: `GLT-E0315`.
- `trailing = dist.atr(14, 2)` is shorthand for `trail(dist = dist.atr(14, 2))`.
- **Trailing by distance** (`dist`): SL = best profit peak since the start minus `dist` (buy), or best trough plus `dist` (sell). **ATR uses the value of the most recently closed bar** and does not change within the bar (to avoid repaint).
- **Trailing by series** (`follow`): SL = the value of `follow` at the most recently closed bar. The program must supply `follow` on every bar (a stateful function, outside any branch). Trailing never **loosens** SL: if `follow` retreats, SL stays where it is.
- `start`: until profit reaches `start`, SL stays as originally set.
- `step`: avoids sending SL modifications too frequently. By default the runtime uses `max(tick_size, 1% of the initial sl_dist)` (provisional, decision 3.8).
- SL moves on each bar (program timeframe) in `strategy` and in `expert` with `on_bar`. For an `expert` with `on_tick`, it moves on each tick, but the frequency sent to the broker is batched: at most **one modify per second per position** (provisional, decision 3.8).
- Each SL move produces a TGS-13 `modify` message (Appendix B), also batched to at most one message per second per position.
- When the moved SL is hit: a `stopped_out` event with `ev.cause = "trailing"`.

[reference: Pine `strategy.exit(trail_price, trail_points, trail_offset)` · MQL5 `CTrade::PositionModify` in a loop, or `CTrailingStop` in the Standard Library]

### 4.7 `break_even`: move SL to breakeven

```
fn be(
    at:     StopSpec | TpHit,                // profit level to reach: dist.*, r(n), or tp_hit(n)
    offset: float<dist> = dist.price(0)      // move to entry price plus offset in the favorable direction (to cover fees)
) -> BreakEven
fn tp_hit(n: int) -> TpHit                   // when the n-th tp level has been hit
```

- When profit reaches `at` (measured from the fill price), SL is moved to `avg_price ± offset`, **once**. It is not moved if the current SL is already better.
- Used together with `trailing`: break-even runs first; trailing continues after passing `start`.
- Produces a `modify` message.

```glot
trade.buy(size = risk_pct(1%), sl = dist.atr(14, 1.5), tp = r(3),
          break_even = be(at = r(1), offset = dist.pips(2)), reason = "trend_long")
```

### 4.8 `expiry`: pending-order lifetime

| Value | Meaning |
| --- | --- |
| `gtc` | Valid until cancelled (default) |
| `day` | Expires when the exchange closes the trading session (per `symbol_info().session`), or at the end of the UTC day for 24/7 symbols |
| `30m`, `4h`, `2d` (type `duration`) | Expires after that duration from the moment of placement (below) |
| `until(t)` | Expires at moment `t` (`time`) |

- **Moment of placement** (decision 1.125). `day` and a `duration` are counted from the moment the `trade.*` call runs: `timenow` of that run (a bar run in history: the bar's `time_close`; `on_tick`: the tick's `time`; `on_timer`: the timer's moment; `on_bar(tf)`: see §9.2), not from the bar or path point where the order becomes active (4.17). The expiry moment is fixed then and stored in `Order.expiry`; a `trade.modify` with a new `day` or `duration` counts from the moment the modify call runs. An expiry moment at or before the moment of placement is `GLT-R2109`.
- Meaningful only for pending orders. A `market` order carrying an `expiry` other than `gtc`: warning `GLT-W0311`, the value is ignored.
- Expiring before a fill: an `expired` event, and if it is the next bar (strategy), `orders` no longer contains the order.
- `expiry` in the past: `GLT-R2109`.
- If the broker does not support this expiry type: the runtime emulates it by cancelling at the right time (with a delay of a few hundred milliseconds).

### 4.9 `oco`: one-cancels-the-other group

- Pending orders with the same `oco` string (same symbol, same program) form a group. When one order **fills (partially or fully)**, the other orders in the group are cancelled automatically. Each cancelled order produces a `cancelled` event with `ev.cause = "oco_cancel"` and a TGS-13 `cancel` message (decisions 1.43).
- At most 10 orders per group; a group with a single order ignores `oco`.
- SL/TP attached to an order (4.4) use the broker's own OCO group; `oco` here concerns entry orders only.
- If the broker does not support OCO: the runtime emulates it. The delay between two almost simultaneous fills can cause both to fill; the report records this.

### 4.10 Price and volume rounding, min/max checks

**Price** (`price`, `trigger`, absolute SL/TP levels and those computed from distances):

1. Round to a multiple of `tick_size` per `round`: `nearest` (default, to the nearest step; exactly halfway between two steps takes the step **farther from 0**, as in `core.md` §2.4; for positive prices, the larger step) or `toward_safety`.
2. `toward_safety` rounds **toward smaller risk**: SL closer to the entry price; TP also closer to the entry price (easier to reach, smaller profit); the pending order price closer to the current price. With `risk_pct`, volume is computed **after** SL is rounded, so risk does not exceed `p`.
3. There is no "invalid price" error from a step mismatch; `NormalizeDouble` is not needed (spec §4.4).

**Volume:**

1. Compute `q` per 4.3.
2. **Round down** to a multiple of `qty_step`. **Never round up.** Reason: rounding up makes the real risk exceed `risk_pct`.
3. If `q < min_qty` after rounding: **drop the order**, returning `ok = false` with `reason.code = "GLT-R2101"`, `detail = {computed: "0.0041", min_qty: "0.01", risk_pct: "1.0%", equity: "…"}`. Log it. It is never raised to `min_qty`.
4. If `q > max_qty`: per `oversize`. `reject` (default): `GLT-R2102`. `cap`: reduce to `max_qty` (real risk is smaller than intended; logged). `split`: `n = floor(q / max_qty)` orders of `max_qty`, then one order for the remainder `q - n × max_qty` when it is at least `min_qty` (a smaller remainder is dropped, never rounded up; the parts' total in `trade.events` and the replay log shows the smaller quantity, decision 1.118); same `id` with suffixes `#1`, `#2`, ... in that order. More than 20 parts: the whole order is rejected with `GLT-R2102` and nothing is placed. The parts pass the risk gate together, as one order of their total volume (decision 1.97).
5. Exceeding the symbol's `max_qty_total`: `GLT-R2102` (no `cap`/`split`). As MT5 `SYMBOL_VOLUME_LIMIT`, the limit is **per direction** (decision 1.98): the volume on the order's side is the open positions on that side, plus the unfilled pending orders on that side, plus this order. Hedging: every position on that side counts. Netting: the position counts as it would be after the order fills, so an opposite order counts only the part that reverses the position. An order that only reduces a position is never rejected by this limit.
6. `lots(x)`: `x` is checked to be an exact multiple of `qty_step` (not rounded); if not, it is rounded **down** and a warning is logged. `x < min_qty`: `GLT-R2101`.
7. Enough `margin_free` (6.1) for the rounded volume: if not, `GLT-R1015` (rejected, volume is not reduced). In backtests and paper trading with `account = hedging`, every position takes margin for its **full volume**: opposite positions on one symbol get no hedged-margin discount, unless the symbol's catalog entry states a hedged-margin rate (MT5 `SYMBOL_MARGIN_HEDGED`). Live, the broker's margin applies (decision 1.104).

### 4.11 Netting, hedging and opposite-direction orders

Declared at the top of the program with `account = netting | hedging` (spec §3). In live trading it is compared with the **real** account type at the broker: if they differ, the session **does not start**, `GLT-R0301`. Backtest and paper trading follow the declaration.

**Netting** (one position per symbol):

| Situation | Result |
| --- | --- |
| Order in the same direction as the position | Adds to the position; `avg_price` is recomputed as a weighted average. SL/TP **passed with the order** (if any) replace the current SL/TP of the whole position; if not passed, the old ones are kept |
| Opposite order, volume < position | Reduces the position (partial close); profit or loss of the closed part becomes `trades.closed` |
| Opposite, volume = position | Closes the position |
| Opposite, volume > position | **Reversal**: closes the whole old position, the remainder opens a new opposite position with this order's SL/TP. TGS-13: two messages, `close` then `open`, with consecutive `seq` |
| Opposite and `reduce_only = true` | Volume is capped at the position volume, **no reversal**. No position: `GLT-R2108` |
| `risk_pct` with an opposite order | Volume is computed from the new order's SL (as seen), then the rules above apply |

**Hedging** (several positions per symbol):

- Each filled order becomes **its own position**, with its own `id`. An opposite order **opens an offsetting position** and does not close the old one. To close: `trade.close(id)`.
- An `id` duplicating an open position or an existing pending order: `GLT-R2002`. To change, use `trade.modify`.
- `reduce_only = true` is allowed only with a valid `id` pointing to a position; the volume cannot exceed that position's volume.
- The `risk.max_positions_per_symbol` limit (§8) is often used together.
- Margin and `max_qty_total` count each position in full; opposite positions do not offset each other (4.10, decisions 1.98, 1.104).

A `trade.order` in an `expert` always has an `id` (or one is assigned automatically) so it can be `modify`/`close`d later.

### 4.12 `max_slippage`

- The maximum distance between the **reference price at the time of placing the order** and the fill price, in price terms (label `dist`). `dist.price(1.5)`, `dist.pips(3)`, `dist.points(30)`, or any `dist` expression can be used.
- Reference price: `data.tick().ask` (buy) or `.bid` (sell) at send time; with no tick, the bar close price minus/plus the spread.
- **Only fills that open or increase a position** are limited (decision 1.99). Fills that close or reduce one (SL, trailing SL, break-even SL, TP, `trade.close`, `trade.close_all`, `reduce_only` orders, the kill switch, a margin call) are never dropped or cancelled for slippage: getting out comes first. Their slippage is recorded in the replay log and in the `ClosedTrade`.
- Live: sent to the broker as the allowed deviation (`deviation` in MQL5) for opening orders. A fill farther away is rejected by the broker, or the runtime cancels the unfilled part: `GLT-R1014`. Exits are sent with no deviation limit where the broker allows it (SL and TP held at the broker have none).
- `effective = min(order's max_slippage, risk.max_slippage)`; the bot user can also only set it tighter (§8.3).
- Backtest and paper trading: an opening fill whose slippage would exceed `max_slippage` is dropped (`GLT-R1014`); exit fills always fill and take the cost model's slippage in full.
- This number goes into TGS-13 `max_slippage` with `unit = "price"` (or `pip`), so a receiver skips the order when the price deviates too far.

### 4.13 `trade.modify`

```
fn trade.modify(
    target:      string,                 // id or order_id of a pending order or position
    sl:          StopSpec? = keep,       // keep = leave unchanged; na = remove SL
    tp:          TpSpec?   = keep,
    trailing:    Trail?    = keep,
    break_even:  BreakEven? = keep,
    price:       price?    = keep,       // pending orders only
    trigger:     price?    = keep,       // pending stop_limit only
    size:        Size?     = keep,       // pending orders only: change volume
    expiry:      Expiry?   = keep,       // pending orders only
    max_slippage: float<dist>? = keep,
    reason:      string,
    symbol:      symbol = symbol
) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: modify] [mode: live blocked for AI]
   [reference: Pine strategy.exit again with the same id (update) · MQL5 CTrade::PositionModify, OrderModify]
```

- `keep` is a special value of the parameter type: no change. Passing `na` means **remove** (for example, remove TP). Omitting a parameter = `keep`.
- `target` does not exist: `GLT-R2003`.
- `dist.*` distances are computed from the position's **`avg_price`** (not the current price) when modifying an open position; from `price` when modifying a pending order.
- Moving SL in the direction that **increases risk** (widening SL) is allowed for an open position, but goes through the risk gate like a new order (§8.3): `max_portfolio_risk` is checked. Moving in the direction that reduces risk always passes.
- Modifying an order inside the freeze zone (`freeze_level`): `GLT-R2105`.
- With `tp` as multiple levels: replaces the whole list of remaining levels; levels already hit are skipped, and percentages are computed on the volume still remaining.
- Netting: `target` is the position's `id` (or the symbol), and modifying SL/TP applies to the whole position.

**What can be modified (decision 1.62):**

| Parameter | Open position | Pending order (not yet filled) | Partly filled pending order |
| --- | --- | --- | --- |
| `sl`, `tp`, `trailing`, `break_even` | Yes | Yes | Yes (apply to the filled part's position and to the rest when it fills) |
| `price` | No | Yes | Yes (the unfilled rest) |
| `trigger` | No | `stop_limit` before it triggers | No |
| `size` | No (use `trade.close` or a new order) | Yes: the new total volume, computed and rounded as in 4.3 and 4.10 at modify time | No |
| `expiry` | No | Yes | Yes |
| `max_slippage` | Yes (kept with the position and reported for its closing fills; it never blocks an exit, 4.12) | Yes | Yes |

- A parameter marked "No" that is passed with a value other than `keep`: rejected with `GLT-R2111` (`MODIFY_FIELD`); nothing changes. The side, the `type`, `id`, `oco` and `symbol` of an order cannot be modified: cancel and place a new order.
- A modify is all or nothing: every new value is checked (price side `GLT-R2106`, `stops_level` and `freeze_level` `GLT-R2105`, past `expiry` `GLT-R2109`, risk gate) before any is applied.
- A pending order keeps a distance `sl`/`tp` as a distance: when `price` changes, the provisional levels in `orders` are recomputed from the new `price`, and the final levels from the fill price (4.4).
- A modify that changes nothing (every value equals the current one): `ok = true`, no `modified` event and no TGS-13 message.
- **When it takes effect:** see 4.18.

```glot
if position.size > 0 and position.pnl_r >= 1 {
    trade.modify("pb", sl = level(position.avg_price), reason = "move_to_be")
}
```

### 4.14 `trade.close`, `trade.close_all`

```
fn trade.close(
    target:       string = na,            // id or order_id of the position; empty = the symbol's position (netting)
    fraction:     float<pct> = 100%,      // percentage of the CURRENTLY REMAINING volume to close, 0 < fraction ≤ 100%
    qty:          qty? = na,              // or state the volume directly (not together with fraction)
    max_slippage: float<dist>? = na,
    reason:       string,
    symbol:       symbol = symbol
) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: close] [mode: live blocked for AI]
   [reference: Pine strategy.close(id, qty_percent) · MQL5 CTrade::PositionClose, PositionClosePartial]

fn trade.close_all(
    symbol:       symbol? = na,           // na = all symbols
    side:         Side? = na,             // na = both buy and sell
    tag:          string? = na,           // close only positions with this tag
    max_slippage: float<dist>? = na,
    reason:       string
) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: close, one message per position] [mode: live blocked for AI]
   [reference: Pine strategy.close_all · MQL5 loop over PositionsTotal + CTrade::PositionClose]
```

- Partial close: volume is rounded **down** per `qty_step`. If the remainder would be smaller than `min_qty`, **everything** is closed (no unclosable crumb is left behind); logged. A closing part smaller than `min_qty`: `GLT-R2101`.
- Passing both `fraction` and `qty`: `GLT-E0316`.
- Closing orders are always allowed through the risk gate, **even when the kill switch is on** (§8.3).
- `trade.close_all` returns one aggregate `OrderResult`: `ok = true` if every closing order passed checks; `detail` holds the number of positions. It may produce several closing orders.
- Pending orders tied to the position (attached pending SL/TP) are cancelled automatically when the position closes fully.

### 4.15 `trade.cancel`, `trade.cancel_all`

```
fn trade.cancel(target: string, reason: string, symbol: symbol = symbol) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: cancel] [mode: live blocked for AI]
   [reference: Pine strategy.cancel(id) · MQL5 CTrade::OrderDelete]

fn trade.cancel_all(symbol: symbol? = na, side: Side? = na, tag: string? = na, reason: string) -> OrderResult
   [only: strategy, expert] [async] [TGS-13: cancel, one message per pending order]
   [reference: Pine strategy.cancel_all · MQL5 loop over OrdersTotal + OrderDelete]
```

- Cancels only **unfilled pending orders** (or the unfilled part). To cancel an opened position: use `trade.close`.
- Order already fully filled: `GLT-R2003`.
- Cancelling an order always passes the risk gate.
- **Inside the freeze level** (decision 1.126). A cancel is a broker check, not a risk check: a pending order whose own price (`trigger` for a `stop_limit` that has not triggered) is at or within `freeze_level` of its reference price (4.4) cannot be cancelled. The cancel is rejected with `GLT-R2105`, the order stays and can still fill; the program may try again on a later run. The distance is measured, like a modify's, from the prices current when the call runs (in a bar run, the bar's close and the matching `ask`). `freeze_level = 0` freezes nothing. `trade.cancel_all` checks each order alone: the frozen ones are rejected, the others are cancelled, and the result has `ok = false` with the number rejected in `detail`. In backtests and paper trading, cancels made by the runtime itself (expiry, OCO, the attached orders of a closed position) are not checked against `freeze_level`; live, the broker's answer decides.

### 4.16 Which TGS-13 message each order produces

Summary (full detail in Appendix B). A message is emitted only when: the application offers signal export (TradeGlot does not) and the developer enabled it for the program, the portability score is ≥ 80, the order does not use `lots`, and the run mode is paper or live (§6.5). Backtests do not emit.

| Function or event | Message | Notes |
| --- | --- | --- |
| `trade.buy/sell/order` with `type = market` | `open` | `order.type = "market"` |
| `trade.buy/sell/order` with `limit` | `open` | `order.type = "limit"`, `limit_price` |
| `trade.buy/sell/order` with `stop`, `stop_limit` | `open` | TGS-13 1.0 has only `market` and `limit`, so `stop` and `stop_limit` orders **cannot be exported yet**. The order runs normally; only the TGS-13 message is missing. |
| Netting reversal | `close` then `open` | |
| `trade.modify`, trailing SL move, `break_even` SL move | `modify` | Batched to 1 message/second/position |
| `trade.close` | `close` | Partial: `size.mode = "fraction"` |
| `trade.close_all` | `close` per position | |
| Intermediate `tp` level hit | partial `close` | Emitted by the runtime (4.5) |
| `trade.cancel`, `trade.cancel_all`, expiry, OCO cancel | `cancel` | |
| Broker fills a pre-attached SL/TP | None | Followers have their own SL/TP from the distances sent in `open` |
| Order blocked by the risk gate | None | Logged only |

### 4.17 Pending orders in backtests and paper trading

Live trading always triggers and fills pending orders at the broker. Backtests and paper trading follow these rules for `limit`, `stop`, `stop_limit` and for the SL and TP of positions (decision 1.60).

**Price path.** The fill model walks a price path through each bar:

| `fill` | Path inside one bar |
| --- | --- |
| `pine` | Four points: `open`, then the extreme nearer to `open`, then the other extreme, then `close`. When `high` and `low` are equally far from `open`, `low` comes first. Consecutive points are joined by straight segments: price passes through every value between them |
| `mt5` | The ticks of the bar in time order. Real ticks are separate points with nothing between them. Ticks simulated from M1 (decision 1.52) are joined by straight segments like `pine`. With no ticks and no M1 data for the bar, the bar itself is its only M1 bar (decision 1.107): the four points of `pine` in the same order (equal distances: `low` first), joined by straight segments |

The first point of every bar (and every real tick) is a **jump**: price did not pass through the values between it and the previous point. Path prices are bid prices; `ask = bid + spread` from the cost model (`ml-and-testing.md` §6.7). With spread 0, `fill = pine` gives TradingView's numbers.

**Trigger conditions** (buy orders and the SL/TP of sell positions compare `ask`; sell orders and the SL/TP of buy positions compare `bid`):

| Order | Triggers when |
| --- | --- |
| buy `limit` at `P` | `ask <= P` |
| sell `limit` at `P` | `bid >= P` |
| buy `stop` at `P` | `ask >= P` |
| sell `stop` at `P` | `bid <= P` |
| `stop_limit` | its `trigger` is reached as for a `stop`; from that point on it is a `limit` at `price` |
| SL of a position | as a `stop` on the closing side at the SL level |
| TP of a position | as a `limit` on the closing side at the TP level |

**Fill price.** An order triggered on a segment fills at its level exactly. An order whose condition already holds at a jump depends on its kind and the fill model (decision 1.84, which amends 1.60):

| Order reached through a gap | `fill = pine` | `fill = mt5` |
| --- | --- | --- |
| `limit`, TP, `stop_limit` working as a limit | the price of the point (better than the level), as TradingView | its own level, as the MT5 Strategy Tester |
| `stop`, SL | the price of the point (worse than the level) | the price of the point (worse than the level) |

`stop` orders and SL fills then take adverse slippage from the cost model; `limit` orders and TP fills never slip (`ml-and-testing.md` §6.7). A `stop_limit` triggered at a point where its limit condition already holds is a limit reached through a gap (table above). Backtests fill every pending order in full; `partial` comes only from a broker.

**Activation.** An order placed while the program runs on a bar takes part from the **next** path point after the run: with `fill = pine`, the next bar's `open` (so an order placed at a bar's close can never fill on that bar); with `fill = mt5`, the next tick. `process_on_close` changes only market orders.

**Several things on one bar.** The path is walked point by point, and everything is decided in path order:

1. An entry that fills on the path gets its SL and TP at once (computed from the fill price, 4.4); they are checked on the rest of the same path, starting right after the fill (the rest of the segment the fill happened on counts).
2. When several orders trigger at the same point, exits of open positions (SL, TP, trailing SL) go first, then pending entries by increasing `order_id`. SL and TP of one position cannot both hold at one point; if a level equals both, SL wins.
3. A fill cancels the other orders of its `oco` group at once (4.9); they cannot fill later on the same path.
4. Trailing SL and break-even move only at bar close (`fill = pine`) or per tick (`fill = mt5`), as in 4.6; a move takes effect from the next path point.

**A path built from the bar itself** (`fill = mt5` with no ticks and no M1 data, decision 1.107) has no times inside the bar: expiry and event times follow the `pine` rules below, and gap fills follow the `fill = mt5` column above. The report states "ticks simulated from bars".

**Expiry.** With `fill = mt5`, an order can fill on ticks with `time` before its expiry moment and expires at the first tick at or after it. With `fill = pine` the bar has no times inside it, so an order takes part in a bar only if its expiry is at or after the bar's `time_close`; otherwise it expires before the bar's path is walked. The `expired` event carries the expiry moment as `time`.

**Event times.** With `fill = pine`, fills and exits on a bar's path carry the bar's `time` (TradingView convention); with `fill = mt5`, the tick's `time`.

### 4.18 When changes take effect, and what `orders` shows

Decision 1.61.

- `trade.*` calls are applied in the order they are made. A `trade.modify` or `trade.cancel` may target an order placed earlier in the same run (by its `id`); the order is changed or removed before it ever becomes active.
- In backtests and paper trading, a modify or cancel takes effect from the next path point (4.17): the next bar's `open` with `fill = pine`, the next tick with `fill = mt5`. An order cancelled on a bar cannot fill on the next bar. Live: when the broker confirms; until then the old values apply at the broker.
- `orders`, `position`, `positions` are a **snapshot** taken when the program body or an `on_*` handler starts. Changes made by `trade.*` during that run appear in the next run (next bar, next event). Live, a new pending order appears once the broker has accepted it.
- An order leaves `orders` when it fills in full, is cancelled, expires or is rejected. A `stop_limit` whose trigger was reached stays in `orders` with `triggered = true` (§5.3); there is no event for the trigger itself.
- Each change produces its `on_trade` event (`expert`) and a `trade.events` entry (`strategy`): `modified` with `cause = "modify"`, `cancelled`, `expired`, `filled`, `partial` (§9.4).

---
