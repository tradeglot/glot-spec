# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: Appendix B: TGS-13 message table per order

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## Appendix B: TGS-13 message table per order

TradeGlot itself offers no signal export; this table is for an application that does.

General rule: emitted only when (a) `account.mode` is `paper` or `live`, (b) the developer enabled signal export in the application, (c) portability score ≥ 80, (d) the order does not use `lots`, (e) the order passed the risk gate. Each message has `signal_id` and `seq`, increasing per bot. The message format itself is defined by the TGS-13 standard, which is published separately; this table defines only which message each order produces.

| Action | `action` | Main fields | Notes |
| --- | --- | --- | --- |
| `trade.buy/sell` market | `open` | `side`, `order.type = "market"`, `size {mode, value}`, `stop_loss`, `take_profit`, `max_slippage`, `reason_code` (= `reason`), `position_key` | `size.mode` is `risk_pct` or `equity_pct`; `notional` is converted |
| `trade.buy/sell` limit | `open` | as above, `order.type = "limit"`, `limit_price` | |
| `trade.buy/sell` stop, stop_limit | not emitted (TGS-13 1.0) | TGS-13 1.0 has only `market` and `limit` | |
| `tp = [...]` multiple levels | `open` + partial `close` | `open` carries the last level; each intermediate level emits `close` with `size.mode = "fraction"` | |
| `trade.modify` (SL/TP/pending order price) | `modify` | `position_key`, `stop_loss`, `take_profit` (new distance, measured from the entry price) | |
| Trailing SL move | `modify` | as above | Batched to 1 message/second/position |
| `break_even` SL move | `modify` | SL = entry price ± offset | |
| `trade.close` close all | `close` | `position_key`, `size.mode = "fraction"`, `value = 1.0` | |
| `trade.close` partial | `close` | `size.mode = "fraction"`, `value` | |
| `trade.close_all` | `close` per position | | |
| Netting reversal | `close` then `open` | Two consecutive messages | |
| `trade.cancel`, `cancel_all` | `cancel` | `position_key` of the pending order | |
| Pending order expires, OCO cancels | `cancel` | | |
| Broker fills SL/TP | not emitted | | SL/TP were already in the `open` message |
| Kill switch `close_all` | `close` per position | `reason_code = "kill_switch"` | |
| Order blocked by the risk gate | not emitted | | Logged |
| Backtest | not emitted | | |

- `valid_until`: by default `issued_at + 5 min` for a market `open`; pending orders use their `expiry` (at most 24 hours); `modify`, `close`, `cancel`: 5 minutes.
- `reason_code`: is exactly the order's `reason`; must be `snake_case`, ≤ 48 characters (TGS-13 uses the example `breakout_long`).
- `instrument.id` is the canonical symbol `TG:...`; a non-canonical symbol cannot be exported (portability score).
- `position_key`: `pos_` + a short code issued by the runtime when the `open` order is accepted; kept until the position is fully closed.
