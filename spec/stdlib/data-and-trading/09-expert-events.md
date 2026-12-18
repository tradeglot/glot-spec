# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing: 9. `expert` events

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 9. `expert` events

An `expert` runs on `on_*` events. `indicator` and `strategy` have **no** `on_*` (the program body runs on every bar, or every tick if `calc_on = tick`). Using `on_*` in another kind: error `GLT-E0702`.

### 9.1 Event signatures

```
on_init { ... }                                  // once at start
on_tick(t: Tick) { ... }                         // every tick
on_bar(tf: timeframe) { ... }                    // when a bar of timeframe tf CLOSES; write several blocks for several timeframes
on_timer(every: duration) { ... }                // periodic
on_trade(ev: TradeEvent) { ... }                 // when the state of an order/position changes
on_deinit(reason: string) { ... }                // once at the end
   [only: expert]
   [reference: MQL5 OnInit, OnTick, OnTimer, OnTrade/OnTradeTransaction, OnDeinit(reason); Pine: none (runs on every bar)]
```

- Each event has **at most one block**, except `on_bar(tf)` (one block per timeframe) and `on_timer(every)` (at most 4 blocks with different periods). Duplicate: `GLT-E0703`.
- No `on_*` block at all: error `GLT-E0704` (nothing to run).
- All `on_*` run **sequentially** on one logical thread, never interleaved. There is no multithreading (spec §12).
- A program may call `trade.*`, `alert`, `draw` in every `on_*` except `on_deinit` (no new orders; `trade.close*` and `trade.cancel*` are allowed for cleanup).

### 9.2 Details of each event

| Event | Runs when | Parameters | Notes |
| --- | --- | --- | --- |
| `on_init` | Once, before every other event | | Time limit: 2 seconds (levels 1 and 2), 5 seconds (level 3); exceeding it gives `GLT-E0401`. Check the symbol, `input`, data readiness. If data is not enough for warm-up, wait (trading does not begin). Call `halt` if preflight (2.4) fails |
| `on_tick(t)` | Every tick of the **primary symbol** (see the note under the table) | `t: Tick` (2.3): `bid`, `ask`, `last`, `volume`, `time`, `spread` | A backtest with no real ticks uses ticks simulated from M1 per `fill = mt5` (spec §9.4, decision 1.52); simulated ticks have `volume = na` and `last = na`. `t` is the same value `data.tick()` returns during the handler |
| `on_bar(tf)` | A bar of timeframe `tf` **closes** (confirmed) | `tf` constant | `tf` ≥ the smallest timeframe of the data. At call time, the built-in data and `data.series` see the bar that just closed |
| `on_timer(every)` | Every `every` by the VM clock (`timenow`), minimum 1 second | | Backtest: by bar/tick time. Schedule and missed firings: see "Timers" below |
| `on_trade(ev)` | Every change in order or position state (9.4) | `ev: TradeEvent` | |
| `on_deinit(reason)` | Once on stop | `reason: string` | Limit 2 seconds. `reason` values: `"user_stop"`, `"error"`, `"kill_switch"`, `"end_of_data"` (end of data in a backtest), `"version_change"`, `"limit_exceeded"`, `"broker_disconnect"` |

Note on `on_tick`: the `universe` is fixed at load time, and an `expert` cannot add symbols while running. `on_tick(t)` fires for the primary symbol only; other symbols are read with `data.tick(s)` (decision 1.4).

`on_bar(tf)` and the `each` block (spec §9.7): put `each s in universe` **inside** `on_bar`, not `on_bar` inside `each`.

**`on_bar(tf)` above the chart timeframe (decisions 1.112, 1.113).**

- The chart's bars are grouped into UTC-aligned buckets of `tf`, as `data.series` groups them (`D1` from 00:00 UTC, `W1` from Monday). A bucket closes at the close of the chart bar that reaches the bucket's end, and `on_bar(tf)` runs then (after that bar's last tick and after the `on_bar` of smaller timeframes, 9.3).
- **After a data gap:** when no chart bar reaches the bucket's end (a weekend, a holiday, missing data), the bucket closes at the first data point after the gap. Its `on_bar(tf)` runs **before** every event of that data point: before its `on_trade`, its `on_tick` and the chart timeframe's `on_bar`. The block sees the closed bucket, not the new bar.
- A bucket the data leaves open at the end of the data never closes, and its `on_bar(tf)` does not run.
- **Which history the block reads:** while `on_bar(tf)` runs, the built-in data, `bar_index` and `ta.*` step by `tf` bars (`close[1]` is the previous `tf` bar). A program-level series has one value per chart bar, so its `x[n]` counts **chart** bars in every block, whatever the block's timeframe; a `var` assigned only in the block keeps its value on the chart bars in between. To read past higher-timeframe values, use the built-in series in the block or `data.series(symbol, tf)`.
- **Which clock the block sees** (decision 1.128). Inside `on_bar(tf)`, for every timeframe: `time` and `time_close` are the open and close times of the `tf` bar that just closed (its bucket, on the calendar of `data.series`), like the other built-in data. `timenow` is the moment the block runs: the close of the chart bar that closed the bucket, which equals `time_close`; after a data gap, the `time` of the first data point after the gap, which is later than `time_close`. Locals, functions called from the block and `session.*` defaults read these values. The gate time of the risk block (§8.1, decision 1.94) is the `tf` bar's `time`, and the moment of placement from which an order's `expiry` counts (§4.8) is `timenow`.

**Timers (decision 1.64).**

- A timer is declared only by its block: `on_timer(every = 5m) { ... }`. `every` is a constant `duration` (a literal, `const` or `input`), a whole number of seconds and at least 1 second; otherwise `GLT-E0210`. A program cannot start, stop or change a timer while running; to pause, check a flag inside the block.
- **Schedule:** a timer fires at every moment `T` with `T mod every == 0`, counted in milliseconds from the Unix epoch (UTC), from the first such moment after `on_init` ends. `every = 1h` fires on the hour, `every = 1d` at 00:00 UTC, whatever the start time.
- **Clock:** backtests and catch-up use the data clock (the `time` of bars or ticks); paper and live use the runtime clock. `timenow` inside the handler is `T`. The data seen is the state after the last event before `T`.
- **Missed firings are merged:** when the clock moves past several due moments at once (a bar-only backtest, a market gap, a slow handler), the timer fires **once**, for the latest due moment. In backtests this happens before the events of the data point that moved the clock, unless the due moment equals that point's time.
- **Due exactly at a data point** (decision 1.81): when the due moment equals the `time` of a bar close or a tick, the timer fires **after** every other event of that point: its `on_trade`, its `on_tick`, and the `on_bar` of every timeframe that closes then (priority table in 9.3). The handler sees the state after those events. A due moment strictly before the point fires before them.
- Timers fire while the market is closed in paper and live, but a backtest has no clock between data points. Do not count timer firings to measure time; compare `timenow` with a stored `time`.

### 9.3 Call order when several events arrive at once

Events are queued by **time of occurrence** (VM `time`). At the same moment they follow the fixed priority order below; this way backtest, paper trading and live give the same order (deterministic):

| Priority | Event |
| --- | --- |
| 1 | `on_init` (start-up only; everything else waits) |
| 2 | `on_trade` (fill, SL/TP, cancel, expiry: state is updated before the program acts) |
| 3 | `on_tick` |
| 4 | `on_bar(tf)`: **smaller timeframe first, larger timeframe after** (M15 before H1 before H4); within the same timeframe, by declaration order in the file |
| 5 | `on_timer`: by declaration order |
| 6 | `on_deinit` |

In summary, the order is `on_trade`, then `on_tick`, then `on_bar` (smaller timeframe first), then `on_timer` (decision 1.45).

- A closing bar produces events in this order: **the bar's last tick** (`on_tick`) → the `on_bar` of every timeframe that closes at that moment. `on_bar` always runs after the last tick.
- A tick that fills an order: `on_trade(filled)` runs before the `on_tick` of that same tick.
- While an `on_*` is running, new events are **queued** and do not interrupt. The queue holds at most 1,000 events; on overflow, old ticks are dropped (merged) and `on_trade` events are **never** dropped. Dropped ticks are logged; `GLT-R0501` when `on_tick` is persistently too slow (provisional, decision 3.11).
- An `on_trade` produced by your own order in the same event (for example `trade.buy` in `on_tick` followed by an immediate fill) runs **after** the current `on_tick` ends, not nested inside it.
- Several `on_trade` at the same moment: by increasing `order_id`. Fills and exits found on one bar's price path (`trade` §4.17) are delivered in path order; at one path point, exits of open positions come before entries (decision 1.65).

### 9.4 `TradeEvent`

```
struct TradeEvent {
    kind:          TradeEventKind   // filled | partial | closed | rejected | modified | cancelled | expired | stopped_out | tp_hit
    time:          time
    order_id:      string?
    id:            string?
    position_id:   string?
    symbol:        symbol
    side:          Side             // order side; for closed, stopped_out, tp_hit the position's side (decision 1.83)
    qty:           qty              // volume of the event (how much filled, how much closed)
    price:         price?           // fill price or close price
    pnl:           money?           // realized profit or loss of the event (when closing)
    qty_remaining: qty?             // position volume remaining after the event
    tp_index:      int?             // tp level index (1, 2, ...) when kind = tp_hit
    cause:         string?          // detailed cause (see table)
    reason:        Reason?          // only when kind = rejected
    tag:           string?
}
```

Meaning of `kind` (each cause maps to **exactly one** `kind`, no overlap; decision 1.43):

| `kind` | When | Possible `cause` |
| --- | --- | --- |
| `filled` | Entry order fills completely (opens or increases a position) | |
| `partial` | Entry order fills **in part**, the rest waits | |
| `closed` | A position closes (fully or partly) **not** due to SL/TP: `trade.close`, netting reversal, kill switch, margin call, end of data | `manual`, `reverse`, `risk`, `kill_switch`, `margin_call`, `end_of_data`, `external` |
| `rejected` | An order is blocked or rejected by the broker (has `reason`) | |
| `modified` | SL/TP/price/volume changed (by `trade.modify`, trailing, break-even, a corporate action) | `modify`, `trailing`, `break_even`, `corporate_action`, `external` |
| `cancelled` | A pending order is cancelled before it fills (including OCO cancellation) | `oco_cancel`, `external` |
| `expired` | A pending order expires | |
| `stopped_out` | A position closes by hitting **SL** | `sl`, `trailing`, `break_even` (SL already moved to breakeven) |
| `tp_hit` | A **TP** level is hit; may be a partial close (`qty_remaining > 0`) or the last | |

- `rejected` is both an event and an `OrderResult`: the program receives both. An order blocked **before** sending (risk gate, parameter checks) returns immediately in `OrderResult` **and** emits `rejected`; an order the broker rejects **after** sending emits only `rejected` (since `OrderResult` already returned `ok = true`).
- `filled`/`partial` carry the real fill `price`; `qty` is the part filled in that batch.
- For `stopped_out`/`tp_hit`, `pnl` is the realized profit or loss of the **closed part**.
- OCO cancellation sends `cancelled` with `cause = "oco_cancel"`.
- `cause = "external"` marks changes made by the user or the broker **outside** the program (the user closes an order manually in the application, the broker liquidates); it accompanies the kind that describes the change (for a closure, `closed`).
- A stock split during a run sends `kind = modified, cause = "corporate_action"` (2.1, decision 1.39).

**Fields set for each `kind` (decision 1.65).** `kind`, `time`, `symbol`, `side` are always set. `side` is the side of the order, or of the position for `closed`, `stopped_out`, `tp_hit`: for these exits it is the side of the position that closed, **not** the direction of the closing deal, so a long position stopped out by a sell gives `side = buy` (decision 1.83). `time` is when the change happened (with `fill = pine`, the bar's `time`, `trade` §4.17). A field not listed for a kind is `na`.

| `kind` | `order_id` | `id` | `position_id` | `qty` | `price` | `pnl` | `qty_remaining` | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `filled`, `partial` | yes | yes | yes (the position opened or increased) | filled now | fill price | | position volume after | |
| `closed`, `stopped_out`, `tp_hit` | yes (the closing order) | position's `id` | yes | closed now | close price | yes | position volume after | `cause`; `tp_index` for `tp_hit` |
| `modified` | for a pending order | yes | for a position | `0` | | | | `cause` |
| `cancelled`, `expired` | yes | yes | | unfilled volume | | | | `cause` for `cancelled` |
| `rejected` | yes, if one was issued | yes | | requested volume | | | | `reason` |

`tag` is set whenever the order or position has one.

```glot
expert "Safety Net" (account = hedging)

on_trade(ev) {
    if ev.kind == stopped_out {
        alert("SL {ev.symbol} {ev.pnl}", freq = all)
    }
    if ev.kind == tp_hit and ev.tp_index == 1 {
        trade.modify(ev.id, sl = level(position(ev.symbol).avg_price), reason = "be_after_tp1")
    }
}
```

### 9.5 `var`/`varip` and per-tick save/restore

Spec §5 defines `var` (restored to the start of the bar on each tick) and `varip` (not restored). Here we fix how each is stored for each program kind.

**`strategy`, `indicator` with `calc_on = tick`:**

1. At the start of each bar, the runtime snapshots the **bar state** (every `var`, the state of `ta.*` functions, `data.series`).
2. On each mid-bar tick: restore `var` and the state of stateful functions to the start-of-bar snapshot, run the program body, produce that tick's result.
3. Bar closes: the `var` values of the last run (the closing tick) become the **committed** state and are the snapshot for the next bar.
4. `varip` is **not** restored: it keeps its value across ticks; restored only on restart. Counting ticks, or keeping a flag "already entered in this bar", uses `varip`.
5. `calc_on = close`: the program body runs once at close; every `var` persists across bars, with no mid-bar restore.
6. Consequence: signals that use `var`/`varip` between ticks can make results differ between backtest (no real ticks) and live; the repaint detector (spec §18) catches this error.

**`expert`:**

1. Program-level variables (`mut`, `var`, `varip` outside `on_*`) **persist for the whole session**, like MQL5 globals. They are not restored per tick or per bar. `var` and `varip` in an `expert` are **the same thing** (both persist across every event); noted to avoid confusion with `strategy`.
2. Variables declared with `let`, `mut` **inside** an `on_*` block live for that call.
3. `var`/`varip` declared **inside** an `on_*` block are static variables of the block: initialized once, kept across calls.

**Save on stop and restore on restart (paper, live):**

- During a session, the runtime saves a **checkpoint**: the value of every `var`, `varip`, the `expert`'s program-level variables, the state of `ta.*` functions, the `risk` counters (daily loss, trades today, losing streak, kill-switch time), the cumulative `trades.stats`. It writes a checkpoint every 500 bars and on shutdown (decisions 1.45, 3.4). The data sits with the replay log (spec §17) and belongs to the user.
- When restarting **the same package** (same `package_hash`) with the **same parameters**: load the latest checkpoint, reload data from that moment, **replay the missing bars** to catch up in a catch-up phase (no orders are sent again for the old bars: orders during catch-up are **blocked**, with `GLT-R0502` "catching up"), then continue running.
- Different package or parameters: `var` is not restored; a fresh start, but real `positions`/`orders` are still read from the broker (positions are not abandoned). The program is responsible for handling "orphan" positions in `on_init`.
- The program has **no** direct read/write to checkpoints and no file-saving function (spec §12). The checkpoint size is capped at the resource level's memory limit (64/128/512 MB); exceeding it gives `GLT-E0401` (decision 3.14). A checkpoint holds part of the running VM's state, which the same limit already caps, so a run that stays within its level always has a checkpoint that fits.
- Backtests do not restore (they run from the start).

---
