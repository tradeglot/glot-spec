# Export tables: 5. Open items

Part of [export.md](../export.md) (index, levels and workflow).

## 5. Open items

1. Verify the current Pine limits (request calls, plots, loop time, compile size) and the list of Pine built-ins whose formula equals Glot's (§2.2), in conformance before G3.
2. Decide whether `strategy` with `fill = pine` exported to MQL5 should emulate Pine's next-bar-open fill in the EA (closer backtest numbers, but unusual live behavior) or keep MT5 market fills (current proposal: keep MT5 fills, report `approx`).
3. `map` iteration order in Pine v6 and `CHashMap` (to verify; the helper fixes insertion order in MQL either way).
4. Whether to export `test` blocks as a separate check script (Pine: a second indicator that plots pass or fail; MQL5: a script run in the Strategy Tester). Proposed: not in 1.0.
5. cTrader (cBot, C#) and NinjaScript targets: out of scope; revisit once more broker platforms are supported.
