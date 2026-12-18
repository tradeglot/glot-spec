# Glot 0.3 standard library: machine learning, testing, replay, logging, backtest: 4. `test`, `fixture`, `expect`: testing in the language

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 4. `test`, `fixture`, `expect`: testing in the language

### 4.1 The `test` block

```glot
test "test name" (timeout = 5s, tags = ["session", "risk"]) {
    ...
}
```

- Parameters in parentheses are optional. For `timeout` defaults see §4.7.
- `test` runs via `glot test` and automatically on every compile on the marketplace. A `test` block must not affect the package that runs live (it is stripped at packaging).
- Inside `test`, `run(...)` runs the very program that contains the `test` block.
- `test` runs in the same deterministic VM: no network, no system time, no files outside the package's `tests/` folder.

### 4.2 `run`

```
fn run(
    bars: Bars,
    inputs: map<string, InputValue> = {},
    mode: SimMode = history,
    fill: FillModel = (per program),
    account: AccountSpec = {},
    symbol: SymbolSpec = (per bars)
) -> RunResult

enum InputValue { int, float, bool, string, time, duration, timeframe, session, color, symbol, choice }
enum SimMode { history, realtime_sim }
enum FillModel { pine, mt5 }                 // values of `fill` in the program declaration (spec §9.4)
struct AccountSpec {
    capital:  money       = money(10_000, "USD")
    currency: string      = "USD"
    type:     AccountType = netting
    leverage: float       = 100
    costs:    Costs       = costs.none
}
```

| Parameter | Meaning |
| --- | --- |
| `bars` | Bar data from `fixture.*` |
| `inputs` | Overrides `input` by name: `{ sess: session("0900-1500"), len: 30 }`. The parameter has type `map<string, InputValue>`: `InputValue` is a sum type (a special library enum carrying data, which users cannot declare themselves) covering the types that `input` accepts; the literal `{name: value}` implicitly lifts each value to `InputValue` (`core.md` §10.1). Unknown name: `GLT-E1008`. Wrong type or outside `min`/`max`: `GLT-E1008` |
| `mode` | `SimMode`: `history` (default; runs each closed bar) \| `realtime_sim` (simulates each tick inside the bar, used by `repaint_check`; tick order in §6.6). Not to be confused with `account.mode` (`backtest`, `paper`, `live`; `data-and-trading.md` §6.5) |
| `fill` | `pine` \| `mt5`; defaults to the program declaration |
| `account` | The `struct AccountSpec` above; a partial literal such as `{ leverage: 50 }` takes defaults for missing fields |
| `symbol` | Symbol info: tick size, volume step, point value, session. Defaults to the `fixture` (for example `tick_size = 0.01`) |

```
struct RunResult {
    trades: array<ClosedTrade>        // one record type for closed trades (decision 1.7)
    equity: array<EquityPoint>        // per bar, valued at the close price
    signals: array<SignalRec>         // internal signal messages (spec §9.3)
    logs: array<LogRec>               // log.* in this run
    metrics: Metrics                  // §6.8
    errors: array<RunError>           // run-time errors (GLT-E04xx...), empty if none
    bars_run: int
    steps_used: int                   // maximum step cost in a single bar
}

struct EquityPoint { time: time, equity: money, balance: money, drawdown_pct: float }
```

`run(...).trades` returns `array<ClosedTrade>`, the same record that `data-and-trading.md` §5.4 defines. `TradeRec` no longer exists. Fields used in `test`:

| Field | Meaning |
| --- | --- |
| `entry_price`, `exit_price` | Entry and exit prices |
| `entry_time`, `exit_time` | Entry and exit times |
| `side` | `buy` \| `sell` |
| `qty` | Size |
| `sl`, `tp` | Levels at entry (initial SL and TP) |
| `pnl` | Profit and loss after costs (`money`) |
| `pnl_r` | `pnl` divided by the initial risk; `na` if there is no SL |
| `reason`, `exit_reason` | The `reason` string at entry and the cause of exit |

Inside `test`, arrays additionally have a `.count` property (same meaning as `a.size()` in `core.md` §7.1; outside `test` use `size()`), and the functions `all(x in a where ...)`, `any(...)`, and the operator `implies` (already used in the spec §16 example; grammar in `grammar.ebnf`).

### 4.3 `fixture`: synthetic bars

Every fixture is deterministic: the same parameters and `seed` give the same bar sequence bit for bit (generated with the same random generator as `math.random(seed)`). Common parameters:

| Parameter | Default | Meaning |
| --- | --- | --- |
| `bars` | required (first parameter) | Number of bars |
| `start` | `"2026-01-05 00:00"` | Open time of the first bar, string or `time` |
| `tf` | `M15` | Timeframe |
| `tz` | `"UTC"` | Time zone used to interpret `start` |
| `start_price` | `100.0` | Close of the "bar before the first bar" |
| `volatility` | `0.10%` | Standard deviation of per-bar log return (type `pct`) |
| `seed` | `1` | Random seed |
| `tick_size` | `0.01` | Price step; every price is rounded to this step |

Generated bars satisfy `low <= min(open, close) <= max(open, close) <= high` and `volume > 0`.

```
fn fixture.trend_up(bars: int, slope: pct = 0.05%, ...common) -> Bars     // drift +slope per bar plus noise
fn fixture.trend_down(bars: int, slope: pct = 0.05%, ...common) -> Bars   // drift -slope
fn fixture.range(bars: int, center: float = start_price, width: pct = 1%, ...common) -> Bars
        // oscillation held within [center * (1 - width), center * (1 + width)], reverting to center
fn fixture.gap(bars: int, at: int = bars / 2, size: pct = 2%, dir: Side = buy, ...common) -> Bars
        // one price gap: the open of bar at is offset by size from the close of bar at - 1 (no intermediate bars)
fn fixture.spike(bars: int, at: int = bars / 2, size: pct = 3%, dir: Side = buy, ...common) -> Bars
        // one bar with a long wick of size, then closing near the old level
fn fixture.flash_crash(bars: int, at: int = bars / 2, depth: pct = 10%, recover_bars: int = 3, ...common) -> Bars
        // price falls by depth in one bar, then recovers within recover_bars bars
fn fixture.random_walk(bars: int, seed: int, ...common) -> Bars          // seed is required for this function
fn fixture.session_gap(bars: int, close_at: string = "21:00", open_at: string = "22:00", gap: pct = 0.3%, ...common) -> Bars
        // each day has a session break: no bars between close_at and open_at, the next bar opens offset by gap
fn fixture.weekend(bars: int, gap: pct = 0.5%, ...common) -> Bars
        // no bars from Friday 22:00 to Sunday 22:00 (per tz), the Monday bar opens offset by gap
fn fixture.load(path: string) -> Bars       // Glot Candle Format (.gcf) file in the package's tests/ folder
fn fixture.from_csv(path: string, columns: map<string, string> = default_columns, tf: timeframe, tz: string = "UTC") -> Bars
        // columns example: { time: "ts", open: "o", high: "h", low: "l", close: "c", volume: "v" }
```

- `fixture.load` and `fixture.from_csv` read only files in the package's `tests/` folder (files whose hashes are in the manifest), so they stay deterministic.
- `from_csv`: a bad row (missing column, `high < low`, duplicate bar, decreasing time) raises `GLT-E1009` with the line number; it never silently skips.
- Use `fixture.random_walk` when you need random properties; use `trend_*` and `range` when you want predictable results.

### 4.4 `expect`

```
fn expect(cond: bool, msg: string = "")
fn expect_eq(actual: T, expected: T, msg: string = "")
fn expect_near(actual: float, expected: float, tol: float = 1e-9, rel: bool = false, msg: string = "")
fn expect_error(code: string, body: fn() -> void)        // body is a lambda with no arguments: expect_error("GLT-E0401", || { ... })
fn expect_snapshot<T: Display>(value: T, name: string = (auto))
```

| Function | Passes when | Note |
| --- | --- | --- |
| `expect` | `cond == true` (`na` counts as failing) | The report shows the original expression and the value of each side |
| `expect_eq` | Equal in type and value; `float` compares bit for bit | For `float` with tolerance use `expect_near` |
| `expect_near` | `abs(a - b) <= tol` (`rel = true`: `abs(a - b) <= tol * max(abs(a), abs(b))`) | `na` matches only `na` |
| `expect_error` | `body` raises a run-time error with code `code` (for example `"GLT-E0401"`) | Compile errors are not checked by this function but by the implementation's `compile_fail` test suite |
| `expect_snapshot` | Value matches the approved snapshot | §4.5 |

### 4.5 Snapshots (`expect_snapshot`)

- Snapshots are stored in `__snapshots__/<file_name>/<test_name>.snap` next to the source, as normalized text: keys sorted ascending, `float` numbers printed as `shortest round-trip`, `money` and `price` printed as full decimals.
- On the first run, with no snapshot: the test **fails** and creates a `.snap.new` for review (it never writes automatically, so a bot cannot "self-approve" its own results).
- On change: `glot test --update-snapshots` writes `.snap.new`; the developer reviews the line-by-line diff, then runs `glot snapshot accept` to replace the `.snap`. On the marketplace, the approval records the reviewer's name and time in the package history.
- Marketplace CI never auto-approves snapshots.
- Every listed package must have at least 1 test that does not rely on `expect_snapshot` (proposed, §4.8).

### 4.6 Property testing: `forall`

```glot
test "SL is always below the entry price for buy orders" {
    forall(seed in 1..=100) {
        let r = run(fixture.random_walk(2_000, seed = seed))
        expect(all(t in r.trades where t.side == buy implies t.sl < t.entry_price), "seed {seed}")
    }
}
```

- `forall(x in a..=b) { ... }` runs the body for each integer value of `x`. Under the common convention (`a..b` half-open, `a..=b` includes `b`; spec §6), `1..=100` gives exactly 100 cases (1 to 100); `1..100` gives only 99.
- At most 1,000 cases per `forall` and 3 nested `forall` blocks in total (decision 3.2).
- On failure it reports the smallest failing `seed` and the input values; rerunning with exactly that seed reproduces the failure.
- It can iterate over several parameters: `forall(seed in 1..=20, len in [10, 20, 50])`.
- Commonly useful properties: orders do not exceed `max_open_positions`; no orders outside `trading_hours`; risk per trade `<= risk_pct` plus lot-rounding tolerance; equity is never negative when no leverage is used; two runs give identical results (determinism).

### 4.7 Time and step limits

| Item | Default (decision 3.2) |
| --- | --- |
| Time per `test` (wall clock, marketplace reference machine) | 10 seconds; adjustable with `timeout` up to 60 seconds |
| Steps per bar | Per the program's package (spec §13) |
| Total bars per `test` (every `run` of the test counted together, `forall` cases included) | 200,000 |
| Total time of a package's test suite on the marketplace | 120 seconds |

Exceeding a limit: the test fails with `GLT-E1006`. The wall clock only decides pass or fail and never changes the result of any run (same principle as the step limit).

### 4.8 Mandatory rules for marketplace products

1. At least 3 `test` blocks, all passing; otherwise `GLT-E1001` (spec §14).
2. At least 1 test that does not use `expect_snapshot` (proposed).
3. A `strategy` or `expert` with real money: at least 1 test that checks the `risk` block (position limit or trading hours) and 1 test that checks every order always has an SL.
4. Tests rerun on every package change; a test that flips from passing to failing blocks the release.
5. Tests count toward the product quality score on the marketplace, not toward the portability score (spec §19).

### 4.9 Error codes specific to this section (proposed)

| Code | Meaning |
| --- | --- |
| `GLT-E1006` | Test exceeded the allowed time or bar count |
| `GLT-E1007` | Snapshot mismatch or not yet approved |
| `GLT-E1008` | `inputs` in `run` has a wrong name or wrong type |
| `GLT-E1009` | Invalid `fixture.from_csv` or `.gcf` data |

---
