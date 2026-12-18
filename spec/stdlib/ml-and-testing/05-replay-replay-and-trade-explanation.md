# Glot 0.3 standard library: machine learning, testing, replay, logging, backtest: 5. `replay`: replay and trade explanation

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 5. `replay`: replay and trade explanation

Builds on spec §17. A session runs deterministically, so a replay gives results identical to the original; every `K` bars (default 500) the runtime records a hash of the VM state. The replay compares this hash: a mismatch is error `GLT-E1301` (corrupt log or different compiler version). The checkpoint interval is decided (decision 3.4): going back to any bar replays at most 499 bars from the nearest checkpoint.

### 5.1 API

```
fn replay(session_id: string) -> Replay          // opens the session's log; only the session owner can open it
```

| Function / property | Job |
| --- | --- |
| `Replay.step_bar(n: int = 1)` | Run forward `n` bars (or `on_bar` events) |
| `Replay.step_tick(n: int = 1)` | Run forward `n` ticks (if the log has ticks) |
| `Replay.back_bar(n: int = 1)` | Go back `n` bars |
| `Replay.back_tick(n: int = 1)` | Go back `n` ticks |
| `Replay.goto(at: time \| int \| string)` | Jump to a time, a `bar_index`, or an event `id` (order, broker response) |
| `Replay.run_until(cond: string)` | Run until expression `cond` is true, or the session ends |
| `Replay.break_when(cond: string, once: bool = false, hits: int = 1) -> int` | Set a conditional breakpoint; returns the breakpoint id |
| `Replay.clear_break(id: int)` | Remove a breakpoint |
| `Replay.vars() -> map<string, string>` | Value of every program-level variable, `var`, and `input` at the current position, formatted like string interpolation (`core.md` §4.4.3) |
| `Replay.get(name: string, back: int = 0) -> string?` | Formatted value of one variable, optionally `back` bars ago; `na` if there is no such variable |
| `Replay.get_float(name: string, back: int = 0) -> float?` | Numeric value of a numeric variable (`float`, `int`, `price`, `money`, `qty` converted to `float`); `na` if the variable is not numeric. Added for charting while debugging |
| `Replay.history(name: string, n: int) -> array<float?>` | The `n` most recent numeric values of a series |
| `Replay.explain(trade_id: string) -> Explanation` | "Why this trade" (§5.4) |
| `Replay.export_report(trade_id: string \| "all", format: string = "html") -> string \| bytes` | Export a report; `format`: `html` \| `pdf` \| `json`. Returns `string` for `html` and `json`, `bytes` for `pdf` (decision 1.8) |
| `Replay.position -> int` | Current position (event sequence number) |
| `Replay.meta -> ReplayMeta` | Package title, hash, compiler version, inputs, seed, time range |

- **Going back:** nothing runs backward. The replay loads the nearest saved-state checkpoint before the target (about `K` bars), then runs forward to the target; the cost is at most `K` bars per step back.
- **The `cond` expression:** a read-only Glot expression (no `trade.*`, no `alert`, no `log`, no assignment); syntax and type are checked when the breakpoint is set. Examples: `"rsi < 25 and position.size == 0"`, `"bar_index == 4210"`.
- **Read-only:** a replay sends nothing to the broker and does not change the original log.

### 5.2 Contents of the input/output log

| Group | What is recorded |
| --- | --- |
| Session header | `session_id`, SHA-256 hash of the `.glotpkg`, compiler and runtime versions, `input` values used, `seed`, canonical symbol `TG:...`, timeframe, account type (`netting`/`hedging`), mode (`paper`/`live`/`backtest`), start time |
| Input data | Closed bars (OHLCV, open time), ticks (bid, ask, time, volume) if `calc_on = tick` or `on_tick`, other `data.series` data used in the session |
| Broker responses | Order requests sent, acknowledgments, fills (price, quantity, fees, swap), rejections (reason code), latency, order modify/close |
| Risk decisions | Orders blocked or trimmed by the risk gate (`risk` block), with the reason |
| Output signals | Internal signal messages, and TGS-13 if export is on |
| User actions | Pause, stop, `input` changes, order confirmations (gold label) |
| `log.*` | The `log.info/warn/error` lines |
| Verification | State hash every `K` bars; each log block carries a hash chained to the previous block (hash chain) to detect log tampering |

### 5.3 Privacy

1. The log **belongs to the user**. It is stored encrypted; only the session owner can read it. The bot developer, the TradeGlot team, and the marketplace cannot read it without the user's consent.
2. **Never recorded:** passwords, API keys, broker authentication codes, full account numbers (only a hash or the last 4 characters), personal information, conversations with AI.
3. The user exports a "debug bundle" to send to the developer; the bundle is obfuscated: real balances are removed (normalized to `1.00` at session start and scaled accordingly), and broker name and account number are removed. The user must click to agree each time it is sent.
4. Reconciliation with the broker or FxBookCopy in a dispute: only the part related to the disputed order is shared, with the user's consent.
5. Deletion on user request, except for what a market's law requires to be kept. Retention (decision 1.3): hosted replay-log retention is service policy, never shorter than a market's law requires. A user deletion request removes the log within 30 days unless a legal hold applies.

### 5.4 "Why this trade" report

```
struct Explanation {
    trade_id: string
    time: time
    reason: string                          // the order's `reason` string
    conditions: array<CondNode>             // condition tree leading to the order
    snapshot: map<string, float>            // variable values at the bar
    inputs: map<string, InputValue>
    risk_gate: array<GateDecision>          // risk gate passes or trims
    broker: array<BrokerEvent>              // request, fill, slippage
}

struct CondNode {
    expr: string                            // "close crosses_over ema20"
    value: string                           // formatted: "true", "4,116.40", "na"
    truth: bool?                            // true/false if a logical expression; na if not
    line: int                               // line in the source
    children: array<CondNode>
}
```

- The condition tree is built by the compiler from the dependency tree of the `trade.*` call; the developer writes nothing extra (spec §17).
- The `html`/`pdf` report contains: the trade header, a candlestick chart around the trade with the relevant indicator lines, the condition tree with numbers, the size computed from `risk_pct`, SL/TP and rounding, and broker responses. It carries a "paper trading" (teal) or "real money" (gold) label according to the session mode.
- Reports are generated mechanically from a fixed template. If the app adds an AI summary paragraph, it is a separate part labeled "AI summary, not the original record", and it is never in the decision loop.

### 5.5 Error codes (proposed)

| Code | Meaning |
| --- | --- |
| `GLT-E1301` | State hash mismatch: corrupt log or different compiler version |
| `GLT-E1302` | No permission to open this session's log |
| `GLT-E1303` | Invalid break-condition expression (contains a `trade.*` call, assignment, or wrong type) |
| `GLT-E1304` | Log is missing data (retention period expired or deleted) |

---
