# Glot 1.0 standard library: machine learning, testing, replay, logging, backtest: 6. `log` and `backtest`

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 6. `log` and `backtest`

### 6.1 `log`

```
fn log.info<F: Display>(msg: string, fields: F = {})
fn log.warn<F: Display>(msg: string, fields: F = {})
fn log.error<F: Display>(msg: string, fields: F = {})
   // fields is an anonymous struct `{name: value}` whose fields all implement `Display`, e.g. log.info("entry", { id: id, rsi: r })
```

- Uses string interpolation as in the spec: `log.info("entry {id}, rsi {r:.1f}")`.
- **No effect on results:** `log.*` returns no value, cannot be read back by the program, and changes no state; turning it on, off, or exceeding its limits gives the same orders and the same numbers. A `log.*` call only costs compute steps (already counted in the limits).
- `log.error` does **not** stop the program; to stop it, let a run-time error happen naturally or use the `risk` block.
- No secrets: `fields` containing a field named `password`, `token`, `key`, or `secret` are masked as `***` before storing.

Limits (decision 3.3):

| Limit | Value |
| --- | --- |
| Lines per bar or per tick | 20 |
| Length of one line | 500 bytes (truncated, with a truncation marker added) |
| Lines kept in the debug panel (ring buffer) | Latest 5,000 |
| Maximum lines stored in the session log | 100,000 |
| Exceeding a limit | The line is dropped, dropped lines are counted, and "N lines dropped" is shown in the debug panel; no error |

The debug panel shows lines by level, filterable by `info`/`warn`/`error`; clicking a line jumps to that bar on the chart (and opens `replay` at that bar). During optimization or Monte Carlo, `log.*` is turned off for speed; results do not change.

### 6.2 `backtest` configuration

**`backtest` is not a keyword** (the accepted list of 37 keywords, spec §2). It is the API `backtest.config(...)` plus the `[backtest]` section in the `glot.toml` file; it can also be configured through the UI. The two forms below mean the same thing:

```
fn backtest.config(data: DataSpec, split: SplitSpec = split(), costs: Costs, account: AccountSpec = {}, fill: FillModel = (per program)) -> BacktestConfig
fn backtest.run(cfg: BacktestConfig, inputs: map<string, InputValue> = {}) -> BacktestReport
struct DataSpec { symbol: symbol, timeframe: timeframe, from: time, to: time }   // from, to accept `time` or a date string, interpreted as UTC
```

The `backtest.config(...)` syntax used in `test` and the SDK:

```glot
let cfg = backtest.config(
    data    = { symbol: "TG:FX:XAUUSD", timeframe: M15, from: "2023-01-01", to: "2025-12-31" },
    split   = split(in_sample = 70%, out_of_sample = 30%, gap_bars = 50),
    costs   = costs(
        commission = commission.per_lot(money(7.00, "USD")),
        spread     = spread.from_data(fallback = dist.price(0.30)),
        slippage   = slippage.volatility(k = 0.05)
    ),
    account = { capital: money(10_000, "USD"), type: netting, leverage: 100 },
    fill    = mt5
)
let rep = backtest.run(cfg, inputs = { len: 20 })
```

The equivalent in the project's `glot.toml` (strings in place of Glot constants):

```toml
[backtest]
symbol = "TG:FX:XAUUSD"
timeframe = "M15"
from = "2023-01-01"
to = "2025-12-31"
split = { in_sample = "70%", out_of_sample = "30%", gap_bars = 50 }
resource_level = 1          # optional: run at the limits of level 1 (spec §13, decision 1.122); default 3
```

The compiler and `glot test` read the `[backtest]` section when the program does not call `backtest.config` itself; if both exist, the call in code wins.

**Honest defaults:**

| Item | Default |
| --- | --- |
| Data split | 70% in-sample, 30% out-of-sample, with out-of-sample at the end of the time range (spec §18). The same 70/30 rule applies to every timeframe; for M1 and tick the split is by calendar time, never by bar count (decision 1.1) |
| Costs | On. Taken from the symbol's profile (`data.symbol_info`) if available; otherwise error `GLT-E1201`. To run with no costs you must write `costs.none`, and the report states "costs not included" at the top |
| Fill model | The program's `fill` |
| Parameter optimization | Looks only at the in-sample part; the number of trials is counted and recorded in the report |
| Report | In-sample and out-of-sample figures always appear together; a lone in-sample number is never shown |
| Account | Starting capital 10,000 in the account currency; account currency `USD` (decision 1.108) |

**A symbol with no catalog entry** (decision 1.108). A run on data that has no catalog entry (a local data file, a `fixture`) takes these values for every symbol setting the run configuration does not give, and the report lists each value taken from this table:

| Setting | Default |
| --- | --- |
| `currency_profit`, `currency_margin` | The account currency, so `fx = 1` |
| `contract_size` | 1 |
| `tick_size`, `point`, `digits` | 0.01 and 2; when the data's prices have `d > 2` decimal places, `10^-d` and `d` |
| `qty_step`, `min_qty` | 0.0001 |
| `max_qty`, `max_qty_total` | No limit |
| `stops_level`, `freeze_level` | 0 |
| `pip` | None: `dist.pips` uses `tick_size` with `GLT-W0805` (`data-and-trading.md` §7.5) |
| `asset_class` | None (no kind rule applies) |
| `margin_long`, `margin_short`, `account.leverage` | `na`: margin is not checked (`data-and-trading.md` §4.10 step 7 passes) |
| `trade_mode` | `full` |
| `tz`, `session`, `is_24x7` | `UTC`, every hour of every day, `true` |
| `price_basis` | `last` |

Costs have no default: `GLT-E1201` still applies, so the run states its costs or `costs.none`. A canonical symbol written in the program that is not in the catalog is still `GLT-E0221` (`data-and-trading.md` §2.4).

### 6.3 `split`

```
fn split(in_sample: pct = 70%, out_of_sample: pct = 30%, gap_bars: int = 0, mode: string = "tail") -> SplitSpec
fn blocks(n: int, oos: array<int>) -> SplitSpec       // e.g. blocks(5, oos = [2, 4])
```

- `in_sample + out_of_sample = 100%`; otherwise `GLT-E1202`.
- `mode = "tail"`: out-of-sample is the final segment. `split = blocks(5, oos = [2, 4])` is supported (decision 1.51): the range is split into 5 consecutive blocks and blocks 2 and 4 are out-of-sample (avoid it for strategies sensitive to long trends).
- `gap_bars`: the number of bars dropped at the boundary (isolation) so that long indicators do not "see" across to the other segment during warm-up; default 0, recommended equal to the longest indicator length.
- The 70% / 30% split applies to every timeframe. For M1 and tick the split is by calendar time, never by bar count (decision 1.1).

### 6.4 `walk_forward`

```
fn backtest.walk_forward(cfg: BacktestConfig, windows: int, step: duration | int, train: duration | int,
                         anchored: bool = false, optimize: OptimizeSpec? = none) -> WalkForwardReport
```

Window `k` (from 1 to `windows`):

```
test_k  = [T0 + train + (k - 1) * step ,  T0 + train + k * step)
train_k = anchored ? [T0, test_k.from)  :  [test_k.from - train , test_k.from)
```

- `step` is the length of each test segment; `train` is the length of the training segment (rolling, or anchored at the start if `anchored`).
- Each window: optimize parameters on `train_k` (if `optimize` is given), then run with the best parameters on `test_k`; no test segment overlaps its own training segment.
- Output: an equity curve joining the test segments; per-window metrics; aggregate metrics; the **walk-forward efficiency** `WFE = annualized_out_of_sample_return / annualized_in_sample_return`; the number of trials per window.
- `windows * step + train` exceeding the data: `GLT-E1203`.

### 6.5 `monte_carlo`

```
fn backtest.monte_carlo(rep: BacktestReport, runs: int = 1_000, method: string = "shuffle",
                        seed: int = 1, confidence: pct = 95%, ruin_level: pct = 50%) -> MonteCarloReport
```

| `method` | How it works | What changes |
| --- | --- | --- |
| `shuffle` | Permutes the order of trades (no repeats) | Maximum drawdown and the equity curve; net profit stays the same |
| `bootstrap` | Draws trades with replacement, as many as the original trade count | Both profit and drawdown |
| `skip` | Randomly drops 10% of trades (`skip_pct`) | Sensitivity to missed trades |

- Uses `math.random(seed)`: the same `seed` gives the same result (deterministic).
- Output: the 5th, 50th, and 95th percentiles (per `confidence`) of net profit, maximum drawdown, and recovery factor; the probability that equity falls below `ruin_level` of starting capital (probability of ruin).
- Runs on the `r` series (risk multiples) if every trade has an SL, otherwise on the `pnl` series.
- `runs` is at most 10,000; fewer than 200 raises the warning "sample too small".
- Monte Carlo on trade order does not replace out-of-sample validation and knows nothing about new market regimes.

### 6.6 `repaint_check`

```
fn backtest.repaint_check(cfg: BacktestConfig, inputs: map<string, InputValue> = {}) -> RepaintReport
```

Runs the same code twice: `mode = history` and `mode = realtime_sim` (tick by tick, unclosed bars, closing the bar in tick order), then compares bar by bar:

| Comparison | A difference means |
| --- | --- |
| Signals and orders by `(bar time, direction, id)` | Signal repaint |
| `plot` values on a closed bar versus values while the bar was still running | Line repaint |
| Variable values in the order's condition block | Identifies the variable that causes the difference |

**Tick order in `realtime_sim` (decision 1.52).** Inside an M1 bar, ticks are generated in this order: open, then the extreme nearer to open, then the other extreme, then close (the MT5 "OHLC on M1" convention). This matches MT5 Strategy Tester for converted EAs.

```
struct RepaintReport {
    checked_bars: int
    status: string               // "pass" | "warn" | "fail"
    diffs: array<RepaintDiff>    // bar, kind, history value, real-time value, variable causing the difference
}
```

- Values are compared exactly: both runs are deterministic (spec §12), so equal means bit-equal, and `na` equals only `na`. There is no tolerance and no count threshold: one difference decides, and `status` is the worst classification over all compared bars (decision 3.5).
- `calc_on = close`: every difference is `fail`.
- `calc_on = tick`: a signal that changes inside the bar is allowed (no difference) if the signal fixed at bar close matches history; a signal or order that differs from history after the bar closes is `fail`; any other difference (a `plot` value that changes while the bar runs, with the closed-bar value matching history) is `warn`.
- A marketplace report must include the `repaint_check` result (spec §18).

### 6.7 Costs

```
fn commission.per_lot(amount: money, per: string = "side") -> Commission      // per: "side" | "round_turn"
fn commission.per_trade(amount: money) -> Commission                          // per filled order
fn commission.pct(rate: pct, per: string = "side") -> Commission              // % of notional value
fn commission.tiered(tiers: array<CommissionTier>) -> Commission                // tiers by monthly traded notional
struct CommissionTier { from_notional: money, amount: money }                   // from `from_notional` of monthly traded notional upward, `amount` per lot applies; tiers apply marginally (decision 1.51)
fn commission.none() -> Commission

fn spread.fixed(value: dist) -> SpreadModel
fn spread.from_data(fallback: dist) -> SpreadModel          // uses the spread recorded in the bar data; uses fallback when missing
fn spread.by_session(table: array<SpreadSlot>, base: dist) -> SpreadModel     // multipliers by time of day: [{ from: "21:00", to: "23:00", mult: 3.0 }]
struct SpreadSlot { from: string, to: string, mult: float }                  // times "HH:MM" in the symbol's time zone
fn spread.volatility(base: dist, k: float, len: int = 14) -> SpreadModel // base * (1 + k * (atr / sma(atr, 100) - 1)), at least base

fn slippage.none() -> SlippageModel
fn slippage.fixed(value: dist) -> SlippageModel                         // always adverse to the entering side
fn slippage.pct(rate: pct) -> SlippageModel
fn slippage.volatility(k: float, len: int = 14) -> SlippageModel        // k * ta.atr(len) at fill time
fn slippage.random(mean: dist, sd: dist, seed: int = 1) -> SlippageModel // normal truncated at 0, adverse; deterministic by seed

fn costs(commission: Commission, spread: SpreadModel, slippage: SlippageModel, swap: SwapModel = swap.none()) -> Costs
Costs: costs.none
```

- `commission.tiered` uses the monthly traded notional, and tiers apply marginally: each portion of the month's notional is charged at the rate of the tier it falls in (decision 1.51).
- Spread is included in the fill price: a buy fills at `ask = bid + spread`; a close fills at `bid`. For data with only a bid price, `ask = bid + spread`.
- Slippage is always adverse (buy higher, sell lower), including stop orders; limit orders do not slip (they fill at the exact price, or at a better gap price with `fill = pine`; `data-and-trading.md` §4.17, decision 1.84) unless `slippage.limit = true`.
- `swap`: `swap.per_day(long, short)` charges overnight fees at the symbol's day-rollover time, tripled on Wednesday if the symbol uses that rule (verify per venue in conformance, decision 2.23); the default is `swap.none()` with a warning in the report.
- All costs flow into `ClosedTrade.pnl` (net of costs).

### 6.8 Report metrics and formulas

Conventions: `N` closed trades; `pnl_i` is the profit and loss of trade `i` **after costs** (`money`); `E_t` is equity (balance plus unrealized P&L) at the end of bar `t`, starting with `E_0 = starting capital`; `peak_t = max(E_0..E_t)`. `r_i = pnl_i / risk_i`, where `risk_i` is the money lost if the initial SL is hit (with no SL, `r_i = na` and R metrics show "n/a"). A trade with `pnl_i = 0` counts as neither a win nor a loss.

| Metric | Formula | Note |
| --- | --- | --- |
| Net profit | `sum(pnl_i)` | After costs |
| Gross profit / gross loss | `sum(pnl_i, pnl_i > 0)` / `sum(abs(pnl_i), pnl_i < 0)` | |
| Profit factor | `gross_profit / gross_loss` | `na` when `gross_loss = 0` (infinity is not printed) |
| Win rate | `#(pnl_i > 0) / N` | |
| Avg win / Avg loss | `gross_profit / #(pnl_i > 0)` / `gross_loss / #(pnl_i < 0)` | Also shows the ratio `avg_win / avg_loss` |
| Expectancy (R) | `mean(r_i)` over trades with an SL | Expectancy per trade in units of risk |
| Expectancy (money) | `net_profit / N` | |
| Max drawdown | `max_t(peak_t - E_t)` (money), `max_t((peak_t - E_t) / peak_t)` (percent) | Computed on the per-bar equity curve, including unrealized P&L |
| Recovery factor | `net_profit / max_drawdown_money` | `na` if drawdown is zero |
| Sharpe | `mean(d_t - rf_d) / stdev_sample(d_t) * sqrt(A)` | `d_t` is the daily equity return, `rf_d = rf / A`, sample standard deviation (divide by `n - 1`). `A = 252` (stocks, forex business days), `A = 365` (crypto); default `rf = 0` |
| Sortino | `mean(d_t - m_d) / DD * sqrt(A)`, `DD = sqrt(mean(min(0, d_t - m_d)^2))` | `m_d` is the daily minimum acceptable return (default 0); the mean runs over all days, not just negative days |
| Ulcer index | `sqrt(mean(D_t^2))`, `D_t = 100 * (E_t - peak_t) / peak_t` | Sampled at the end of each day; unit is percent |
| Longest losing streak | Longest run of consecutive trades with `pnl_i < 0` | A break-even or winning trade ends the streak |
| CAGR | `(E_end / E_0)^(365 / days) - 1` | |
| Calmar | `CAGR / max_drawdown_percent` | |
| Trade count, time in market ratio, average holding time | Direct counts | |

- Daily return `d_t = E_day_t / E_day_{t-1} - 1`; days follow the configured time zone (default `UTC`). Days with no bars are skipped. Sharpe/Sortino are not computed when `n < 30` days (they return `na`).
- The report records everything: data range, fill model, cost set, number of parameter trials (`trials`), in-sample and out-of-sample results side by side, and the `repaint_check` result. A report missing any item cannot be listed (spec §18).
- Every `money` metric uses fixed decimals; ratio metrics use `float` with a fixed accumulation order (deterministic).
- **Report contents and formatting** (decision 1.106). The report file is glot-report 1.0, a separate open format ([glot-report-schema](https://github.com/tradeglot/glot-report-schema)); the Glot side fixes what goes in it:
  - **Numbers as strings.** Money amounts have exactly the currency's minor-unit digits (`"11.00"` in USD, `"11"` in JPY), prices exactly the symbol's `digits` (`"2034.50"` for a 2-digit symbol), quantities exactly the decimals of `qty_step`. Plain digits and one `.`, a leading `-` for negative values, no `+`, no exponent, no group separator (the international format 4,116.40 is for display only). Each value is rounded once, half away from zero (decisions 1.24, 1.25).
  - **Trade order.** Closed trades are listed by exit time; trades that close at the same moment (several exits at one path point, a `close_all`, `end_of_data`) are ordered by entry time, then by the order in which the entries filled (decision 1.117; market and pending orders number their ids separately, so `order_id` does not give this order). `trades.closed` uses the same order (`data-and-trading.md` §5.4).
  - **Warnings.** `warnings` lists the run's `GLT-W` codes. Rejections (`GLT-R` codes from the risk gate or the order checks) are not listed one by one: the report has one `warnings` entry per rejection code that occurred, in order of first occurrence, whose message gives the number of orders it rejected. Each rejection itself is in the replay log and in `trade.events`.
  - **Warning counts** (glot-report 1.1, decision 1.123). Each code appears in exactly one `warnings` entry, in order of first occurrence, and the entry carries `count`: the number of times the code fired in the run (for a `GLT-W` code, its occurrences; for a `GLT-R` code, the number of orders it rejected). The message still states the number, so a 1.0 reader loses nothing; a reader treats a missing `count` as 1.
  - **Run defaults** (`data.defaults`, glot-report 1.1, decision 1.123). One entry per setting the run took from the defaults of §6.2 (the run-default table and the table for a symbol with no catalog entry) because the run configuration did not give it: the key is the setting's name in lower snake case (`capital`, `currency`, `contract_size`, `tick_size`, `qty_step`, `min_qty`, `stops_level`, `freeze_level`, `trade_mode`, `tz`, `price_basis`, ...), the value the applied value as a string (numbers as decimal strings, `"10000.00"`, `"0.01"`; other values as text, `"UTC"`, `"no limit"`). A setting the configuration gave is never listed; costs never appear (they have no default, `GLT-E1201`). No default used: the field is left out or empty.
  - **Price path** (`data.path`, glot-report 1.1, decision 1.123). The path inside a bar that the fill model walked (`data-and-trading.md` §4.17): `bar` (the bar's own four points: always with `fill = pine`, and with `fill = mt5` when a bar has no ticks and no M1 data), `m1` (`fill = mt5`, ticks simulated from M1 bars) or `ticks` (`fill = mt5`, real ticks). When bars of one run used different paths, `data.path` names the coarsest one (`bar`, then `m1`, then `ticks`).
  - **Net profit rounding** (decision 1.124). Every amount is rounded once to the account currency's minor unit, half away from zero (decision 1.24), at the moment it is booked: a trade's gross result (`(exit - entry) × qty × contract_size`, computed exactly, times the conversion rate when the profit currency differs from the account currency), and each commission, swap and other fee separately when it is charged (spread and slippage are already in the fill prices, §6.7). A trade's `pnl` is the exact sum of its rounded amounts, and `netProfit` (and `trades.stats.net_profit`, `grossProfit`, `grossLoss`) is the exact sum of the trades' `pnl` with no second rounding, so the report's trade list always adds up to the total to the last minor unit. Money values derived by division (`expectancyMoney`, `avgWin`, `avgLoss`) are rounded once, half away from zero, from the exact quotient.

### 6.9 Error codes (proposed)

| Code | Meaning |
| --- | --- |
| `GLT-E1201` | Missing cost profile for the symbol; write `costs.none` explicitly or declare costs |
| `GLT-E1202` | `split` does not add up to 100% |
| `GLT-E1203` | `walk_forward` exceeds the data range |
| `GLT-E1204` | `monte_carlo` has too few trades (fewer than 30) |
| `GLT-W1205` | Number of parameter trials is large relative to the number of trades; the result is likely over-fitted |

---
