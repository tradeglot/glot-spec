# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing

Status: full draft for review · 2026-12-02 · Accompanies `../glot-spec-0.3.md` (§3, §4.4, §9, §13, §17, §19) and `README.md` (signature conventions).
Every function name, field name and error code here may still change before Glot 1.0; a reference implementation runs in Glot Studio (Beta), and gaps it reports are decided in the decision log. Items that were open design questions are resolved in [decisions.md](decisions.md); decision numbers are cited where they changed this file.

## Contents

1. [Built-in series and bar state](data-and-trading/01-built-in-series-and-bar.md#1-built-in-series-and-bar-state)
2. [`data`: data, symbols, symbol info, look-ahead protection](data-and-trading/02-data-data-symbols-symbol-info.md#2-data-data-symbols-symbol-info-look-ahead-protection)
3. [`session`: trading sessions and market hours](data-and-trading/03-session-trading-sessions-and-market.md#3-session-trading-sessions-and-market-hours)
4. [`trade`: place, modify, close, cancel orders](data-and-trading/04-trade-place-modify-close-cancel.md#4-trade-place-modify-close-cancel-orders)
5. [`position`, `positions`, `orders`, `trades`](data-and-trading/05-position-positions-orders-trades.md#5-position-positions-orders-trades)
6. [`account`: account (read-only)](data-and-trading/06-account-account-read-only.md#6-account-account-read-only)
7. [`dist`: distances and pip rules](data-and-trading/07-dist-distances-and-pip-rules.md#7-dist-distances-and-pip-rules)
8. [`risk`: the risk gate](data-and-trading/08-risk-block-the-risk-gate.md#8-risk-block-the-risk-gate)
9. [`expert` events](data-and-trading/09-expert-events.md#9-expert-events)
10. [`alert`](data-and-trading/10-alert.md#10-alert)
11. [`draw`: drawing on the chart](data-and-trading/11-draw-drawing-on-the-chart.md#11-draw-drawing-on-the-chart)
12. [Real-money safety](data-and-trading/12-real-money-safety.md#12-real-money-safety)
- [Appendix A: error codes and rejection reasons](data-and-trading/appendix-a-error-codes-and-rejection-reasons.md#appendix-a-error-codes-and-rejection-reasons)
- [Appendix B: TGS-13 message table per order](data-and-trading/appendix-b-tgs-13-message-table-per.md#appendix-b-tgs-13-message-table-per-order)
- Appendix C: open items are resolved in [decisions.md](decisions.md). Library-wide error registry: [error-codes.md](error-codes.md)

## 0. Conventions used in this file

- Signatures follow `README.md`: `fn name(parameters) -> type`, with `[stateful]`, `[warmup]`, `[reference: ...]`.
- This file adds the following labels:

| Label | Meaning |
| --- | --- |
| `[only: strategy, expert]` | Program kinds allowed to call it. Calling it from another kind is error `GLT-E0701` |
| `[mode: live blocked for AI]` | See §12 |
| `[TGS-13: open]` | Which TGS-13 message type this function produces (Appendix B) |
| `[async]` | The final result arrives later, through `on_trade` or `trade.events` |

- Unit labels follow spec §4.4: `px`, `dist`, `pct`, `money`, `qty`. Unitless numbers are written `float` or `int`.
- Money, prices and quantities are fixed-point decimals (`money`, `price`, `qty`). `time` is Unix milliseconds UTC.
- Numbers use international format: `4,116.40`. A percentage written `1.5%` is a `pct` value; `pct` is stored as a ratio (`1.5%` = `0.015`), `.raw` returns `0.015`, and `.points` does not exist.
- "Counted in the cloud by resource level" refers to the limits table in spec §13.
- Where the library detects a mistake itself, the error has a `GLT-Exxxx` code (compile time) or a `GLT-Rxxxx` rejection reason (run time). The full list is in Appendix A.

---

## Section files

Each section lives in its own file so agents can read one part at a time.

- [1. Built-in series and bar state](data-and-trading/01-built-in-series-and-bar.md)
- [2. `data`: data, symbols, symbol info, look-ahead protection](data-and-trading/02-data-data-symbols-symbol-info.md)
- [3. `session`: trading sessions and market hours](data-and-trading/03-session-trading-sessions-and-market.md)
- [4. `trade`: place, modify, close, cancel orders](data-and-trading/04-trade-place-modify-close-cancel.md)
- [5. `position`, `positions`, `orders`, `trades`](data-and-trading/05-position-positions-orders-trades.md)
- [6. `account`: account (read-only)](data-and-trading/06-account-account-read-only.md)
- [7. `dist`: distances and pip rules](data-and-trading/07-dist-distances-and-pip-rules.md)
- [8. `risk` (block): the risk gate](data-and-trading/08-risk-block-the-risk-gate.md)
- [9. `expert` events](data-and-trading/09-expert-events.md)
- [10. `alert`](data-and-trading/10-alert.md)
- [11. `draw`: drawing on the chart](data-and-trading/11-draw-drawing-on-the-chart.md)
- [12. Real-money safety](data-and-trading/12-real-money-safety.md)
- [Appendix A: error codes and rejection reasons](data-and-trading/appendix-a-error-codes-and-rejection-reasons.md)
- [Appendix B: TGS-13 message table per order](data-and-trading/appendix-b-tgs-13-message-table-per.md)
- [Appendix C: open items](data-and-trading/appendix-c-open-items.md)
