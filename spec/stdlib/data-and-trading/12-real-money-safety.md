# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 12. Real-money safety

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 12. Real-money safety

A summary of TradeGlot's invariant safety rules. **Everything below is the job of the application and infrastructure and is out of reach of a Glot program: a program cannot turn it off, read it to work around it, or configure it to loosen it.**

### 12.1 `live` mode runs only when the user enables and confirms it

1. Every program **runs `backtest` or `paper` by default**. Switching to `live` is an action by the **user** in the application (a "Run with real money" button).
2. When enabled: the application shows a **confirmation** screen with: bot name and version, package hash, broker account (broker name, account type), the effective risk limits (8.3), and a risk warning (you can lose all your capital, past results do not guarantee future results; there is no profit promise). The user must **actively choose "Confirm"**. There is no pre-ticked box.
3. **Re-confirm** after: a package version change, an `input` parameter change, a broker account change, a kill-switch stop (`resume = manual`), or 30 days without running (decision 1.49).
4. `live` mode always carries a **gold label** on every related screen; `paper` carries a teal label. The label is drawn by the application; the program cannot change it.
5. The **Emergency stop** button is always present on every screen in `live` mode, acting as a kill switch `close_all` (8.4) or `block_new` per the user's choice; it is **independent** of the program code (even a hung program).
6. A program **cannot** change `account.mode` (6.5), cannot switch itself from `paper` to `live`, and cannot start another program in `live`.

### 12.2 AI and MCP act on real money only within a delegated authority

- **AI never places a real-money order on its own authority: it acts only within the level the user granted for that account (read, draft, approve each order, or a signed mandate), and an LLM is never in the tick-level decision loop**. Concretely, at the library layer:
  1. A Glot program's `trade.*`, `risk.halt` and "start running live" are never callable by AI or MCP: `GLT-R3004` (reason `AI_FORBIDDEN`). Agent orders go only through the application's agent order gateway, which checks the level, the token's scope and the mandate with the same deterministic risk gate (8.3) before the broker; an order outside the mandate fails with `GLT-R3004` (reason `OUTSIDE_MANDATE`). A chat reply or an MCP elicitation never counts as the user's approval.
  2. AI can: write code, compile, run `backtest` and `paper`, read logs and reports, and suggest parameter changes for the user to approve. AI **cannot**: enable `live`, confirm the confirmation step, change risk limits or a mandate, raise its own level, or withdraw or transfer funds. Cancelling or closing to reduce risk is always allowed.
  3. No Glot function calls an LLM or the network (spec §10, §12). An ONNX model sits inside the package and is deterministic (spec §10); it is not "AI deciding in words".
  4. Once the user has enabled `live`: the program runs per the deterministic code of the confirmed package; no one (including AI) modifies running code without going through re-confirmation (12.1, item 3).
- This applies to both the "AI assistant in Bot Studio" and every third-party MCP client.

### 12.3 The order ticket shows the broker and license number

- Every order in `live` (and every record in the log/order history) is displayed **on the application's order ticket** with: the **executing broker's name** and the broker's **license number** (per TradeGlot's broker registry), along with a gold "Real money" label.
- This display and storage are done by the **application**. A Glot program has no right to add, remove, hide, or change them; no `trade.*` parameter affects the ticket.
- TradeGlot is a technology provider: it does not hold customer funds, has no wallet, and does no order matching of its own; orders always fill at the broker. The broker's response (order ID, real fill price, fees) is written to the replay log.
- TradeGlot's revenue is not tied to volume, profit and loss, or number of orders: the library provides **no** field for per-lot commission or volume bonuses; figures such as `commission` in `ClosedTrade` are the **broker's fees**, not TradeGlot's.

### 12.4 No copy trading inside TradeGlot

- This library has **no** function for copying another account's orders, receiving signals from others to enter orders automatically, or a master/follower list. Copy trading, paid signals, and signal-provider rankings belong to FxBookCopy, a separate service.
- A program only **exports** signals (TGS-13, Appendix B) when the application offers signal export and the developer enables it. TradeGlot offers none. There is no Glot function that receives signals in.

### 12.5 Other constraints

- A program cannot read identity or login information (6.2).
- Every order has a `reason` (4.2); the replay log stores orders and variable snapshots (spec §17); the log belongs to the user.
- Notifications, product descriptions and examples in the documentation make **no** profit promises; every statement about performance carries the risk.
- Running `live` when the program is halted (VM resource limit exceeded): no new orders open; open orders keep their SL/TP at the broker (spec §13).

---
