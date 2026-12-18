# Glot 0.3 decision log

Status: decided · 2026-12-02 · Replaces the former open-questions list. The project owner delegated every open item; the choices below are now normative for the 0.3 draft (first decided for 0.2; meaning unchanged in 0.3).

**Status values**

| Status | Meaning |
| --- | --- |
| decided | Normative. The spec and stdlib files have been updated to match. |
| verify | Default as written in the stdlib. Must be verified numerically against Pine, MT5 or TA-Lib in the reference implementation's conformance suite before Glot 1.0. A mismatch is fixed in the stdlib, not argued. |
| provisional | Proposed number accepted as a default. Measure with early developers and adjust before 1.0. |

Source column: the file and section where the item is specified (paths relative to `spec/`).

## Group 1: design decisions

| ID | Decision | Rationale | Status | Source |
| --- | --- | --- | --- | --- |
| 1.1 | In-sample / out-of-sample split is 70% / 30% for every timeframe, including M1 and tick. For M1 and tick the split is by calendar time, never by bar count. | One rule is easier to explain on marketplace reports; time-based split avoids session bias on dense data. | decided | spec §18; `stdlib/ml-and-testing.md` §6.3 |
| 1.2 | Published-program cost display: the compiler emits a cost record (p95 steps per bar, peak memory, minimum resource level); the listing shows the minimum level plus the two numbers. No new syntax in the language. | Cost is a build artifact, not source code. | decided | spec §13 |
| 1.3 | Hosted replay-log retention is service policy, never shorter than a market's law requires. A user deletion request removes the log within 30 days unless a legal hold applies. | Balances dispute handling against storage cost and privacy law. | decided | spec §17; `stdlib/ml-and-testing.md` §5.3 |
| 1.4 | `universe` is fixed at load time; an `expert` cannot add symbols while running. `on_tick(t)` fires for the primary symbol only; other symbols are read with `data.tick(s)`. | Fixed universe keeps replay and cost estimates deterministic. | decided | spec §9.7; `stdlib/data-and-trading.md` §9.2 |
| 1.5 | Accept every name added during consolidation: `choice(...)` with numbers, `input src = close`, `input ... (optimize = false)`, `account.initial_balance`, `Position.mfe`, `Position.mae`, `SymbolInfo.point_value`, `draw.point`, `InputValue`, `AccountSpec`, `FillModel`, `SimMode`, `DataSpec`, `backtest.config`, `backtest.run`, `CommissionTier`, `SpreadSlot`, `Replay.get_float`, implicit lift of `DistSpec` to `float<dist>`. | Each fills a real gap found while cross-linking files. | decided | spec §8; stdlib files |
| 1.6 | Accept the grammar extensions: `..=`, lambda body `expr` or `block`, struct literal `Name { a: 1 }`, `forall`, `implies`, `test` options `timeout` and `tags`. | Needed by the stdlib and §16; consistent with existing syntax. | decided | `grammar.ebnf`; spec §6, §16 |
| 1.7 | **One record type for closed trades: `ClosedTrade`.** `TradeRec` is removed. `run(...).trades` returns `array<ClosedTrade>`. Field names: `entry_price`, `exit_price`, `entry_time`, `exit_time`, `side`, `qty`, `sl`, `tp`, `pnl`, `pnl_r`, `reason`, `exit_reason`. Spec §16 examples use `t.entry_price`. | Two near-identical records invite bugs in tests and conversions. | decided | `stdlib/ml-and-testing.md` §4.2; `stdlib/data-and-trading.md` §5.4; spec §16 |
| 1.8 | **Add `bytes` to core types** (immutable byte sequence, `len()`, `slice()`, `to_base64()`). `Replay.export_report(format)` returns `string` for `html` and `json`, `bytes` for `pdf`. | Binary output needs a real type; no `any`. | decided | `stdlib/core.md` §4; `stdlib/ml-and-testing.md` §5.1 |
| 1.9 | **Keep `time.change(tf, tz)`; drop `ta.new_period`.** Calendar and session periods use `time.change(tf, tz)` and `session.is_first_bar(s)`. | One concept, one name; `time` owns calendar logic. | decided | `stdlib/core.md` §5.6; `stdlib/ta.md` §8 |
| 1.10 | **Add fill option `process_on_close`** for `fill = pine` (`strategy (..., fill = pine, process_on_close = true)`): market orders created on a bar fill at that bar's close. Maps Pine `process_orders_on_close` and `strategy.close(immediately = true)`. `GLT-W0201` no longer fires for these. Live trading ignores it (always broker fill). | Needed for faithful Pine conversions; backtest only. | decided | `stdlib/compatibility.md` §1.2, §1.6; spec §9.4 |
| 1.11 | Runtime never auto-retries a broker rejection (`GLT-R3002`, `GLT-R3003`). It raises `on_trade` with `kind = rejected`; the program decides. Exception: transport errors before the broker answers are retried once within `max_slippage` time. | Silent retries hide risk and break replay. | decided | `stdlib/data-and-trading.md` App. A.2 |
| 1.12 | Pine `strategy.risk.allow_entry_in` and `max_position_size` live in `compat.pine` only; `iBars` and `iBarShift` live in `compat.mql5` only. No new `risk` keys. | Keeps the native API small. | decided | `stdlib/compatibility.md` §1.6, §3.3 |
| 1.13 | Pine `time_tradingday` maps to `time.bucket(time, D1, tz)`. `ticker.heikinashi` or non-standard bars in `request.security` convert with warning `GLT-W0205`. | Closest native equivalent; non-standard bars are a known repaint source. | decided | `stdlib/compatibility.md` §1.5, §1.10 |
| 1.14 | Add margin fields to `account`: `margin_used`, `margin_free`, `margin_level`, `margin_call_level`, `stop_out_level`, `credit`; `symbol_info().margin_long` and `margin_short`. Read-only. | Conversions of MQL margin checks need them. | decided | `stdlib/data-and-trading.md` §6; `stdlib/compatibility.md` |
| 1.15 | AI may rewrite parts the converter cannot translate. Output is marked "AI-assisted", must pass the same conformance checks, and the conversion report lists every AI-written line. | Useful, but never trusted blindly. | decided | `stdlib/compatibility.md` §6 |
| 1.16 | Native defaults follow Pine: `ta.stochastic(14, 3, 3)`, `ta.cci(20)`. `compat.mql5` uses MT5 defaults (5, 3, 3 and 14). | Most converted scripts come from Pine. | decided | `stdlib/ta.md` |
| 1.17 | Accept the extra `ta` functions: `linreg_slope`, `natr`, `cmf`, `sum`, `fixnan`, `max_all`, `min_all`, `stochrsi`, `stdev_ma`, `tr`. `new_period` is removed (see 1.9). | Common in published scripts. | decided | `stdlib/ta.md` |
| 1.18 | Float division by 0.0 and float overflow yield `na`; NaN is never observable; `int / 0` raises `GLT-E0214`. | Matches the `na` model; no hidden NaN states. | decided | `stdlib/core.md` §1.4–1.5 |
| 1.19 | Comparisons involving `na` (including `!=`) return `false`; `na` in a `bool?` acts as `false` in `and` / `or`; comparison results are always plain `bool`. | Predictable branching, same as Pine for `==`. | decided | `stdlib/core.md` §1.6 |
| 1.20 | `GLT-E0201` also applies to the right side of `and`, `or`, `??` and to both branches of `?:`. | These are conditional evaluation paths; same history-gap risk. | decided | `stdlib/core.md` §1.6; spec §7.1 |
| 1.21 | Unit rules: `px * number` and `px / number` give `px`; `px / px` gives a unitless number; `px * pct` gives `dist`. | Needed for real formulas (mid prices, percent offsets). | decided | `stdlib/core.md` §1.2; spec §4.4 |
| 1.22 | `price` can be compared with and subtracted from `float<px>`; the operation is exact (rational), with no implicit conversion. | Lets order prices be checked against indicator levels safely. | decided | `stdlib/core.md` §2.5 |
| 1.23 | `toward_safety` for SL: buy rounds up, sell rounds down (SL moves toward entry, smaller risk). TP uses `nearest`. | Never increases risk through rounding. | decided | `stdlib/core.md` §2.4 |
| 1.24 | **One rounding rule everywhere: half away from zero.** Applies to `price`, `money`, `round`, `:.2f`, and `account.convert`. `qty` rounds `down` by default. `round(x, digits)` uses the exact binary value (may differ from Pine on near-half cases; listed in conformance). | One rule avoids reconciliation surprises. | decided | `stdlib/core.md` §2.4, §2.7, §3.2 |
| 1.25 | `account.convert` uses half away from zero (supersedes the earlier half-to-even proposal). | Same as 1.24. | decided | `stdlib/data-and-trading.md` §6.3 |
| 1.26 | Currency table pinned per compiler release from ISO 4217 minor units plus the TradeGlot crypto list (USDT 6, USDC 6, BTC 8, ETH 18 internally, displayed at 8). | Deterministic money math across releases. | decided | `stdlib/core.md` §2.6 |
| 1.27 | Day of week is ISO (Monday = 1) in `time.*` and session strings; `compat.pine` and `compat.mql5` convert. | International standard; one rule across modules. | decided | `stdlib/core.md` §5.3; `stdlib/data-and-trading.md` §3.1 |
| 1.28 | Intraday bars anchor at 00:00 UTC; `D1`, `W1`, `MN1` anchor to `tz` (default UTC). Forex daily bars that open 17:00 New York are configured per symbol in `symbol_info().session`. | Matches broker reality without special syntax. | decided | `stdlib/core.md` §5.6 |
| 1.29 | `timenow` is the time of the latest event the VM has processed. | Deterministic; no wall clock. | decided | `stdlib/core.md` §5.2 |
| 1.30 | `timestamp` does not roll out-of-range fields (error instead); non-existent local times move forward; repeated local times take the first occurrence. | Avoids silent date arithmetic bugs. | decided | `stdlib/core.md` §5.4 |
| 1.31 | Regex: RE2 syntax, leftmost-first, no lookaround or backreferences; unmatched groups are empty strings; limits on pattern size and group count. | Linear time, safe in the VM. | decided | `stdlib/core.md` §4.5 |
| 1.32 | Month and weekday names in `format_time` are English; strings are not Unicode-normalized automatically (`str.normalize` is explicit). | Deterministic output; localisation is the app's job. | decided | `stdlib/core.md` §4 |
| 1.33 | No `eigen` in 0.2. `eigen_sym` (fixed-sweep Jacobi, sign convention: first non-zero component positive) is planned for 0.3. | Deterministic eigen solvers need a fixed algorithm first. | decided | `stdlib/core.md` §9 |
| 1.34 | Reference cycles between `class` instances are a compile-time error where detectable (`GLT-E0219`); `weak<T>` is provided for back-references. No cycle collector. | Keeps memory deterministic and simple. | decided | `stdlib/core.md` §10.2 |
| 1.35 | PRNG is PCG32 with per-call-site state, seeded on first call. | Small, fast, well-specified. | decided | `stdlib/core.md` §3.9 |
| 1.36 | `array` statistics skip `na`; `variance` returns a unitless `float`; `array.sum` of `px` is rejected (`GLT-E0801`) while `avg`, `median` are allowed. | Sum of prices has no meaning; averages do. | decided | `stdlib/core.md` §7 |
| 1.37 | In `strategy` and `expert`, `bar_state.is_last` is always `false` and `last_bar_index` equals `bar_index` during backtests. End-of-data cleanup uses `on_deinit("end_of_data")`. | Prevents look-ahead. | decided | `stdlib/data-and-trading.md` §1.3 |
| 1.38 | Canonical symbol prefixes: `TG:FX`, `TG:CR`, `TG:EQ:<market>`, `TG:IX`, `TG:CM` (commodities, spot or CFD), `TG:FU:<exchange>:<root><month><yy>` (futures), `TG:BD` (bonds). | Covers every planned asset class. | decided | `stdlib/data-and-trading.md` §2.4 |
| 1.39 | Stock splits during a run: historical prices are re-adjusted at the next bar; open positions keep broker quantities and prices; `on_trade` receives `kind = modified, cause = "corporate_action"`. | Matches broker statements. | decided | `stdlib/data-and-trading.md` §2.1 |
| 1.40 | `GLT-E0102`: a value from a not-yet-closed higher-timeframe bar flows into an order decision (directly, via a library, or via an input set to `lookahead = on`). | Defines the code precisely. | decided | `stdlib/data-and-trading.md` §2.6 |
| 1.41 | Built-in sessions (exchange local time): `session.asia` 09:00–15:00 Tokyo, `session.europe` 08:00–16:30 London, `session.us` 08:00–17:00 New York, `session.us_equity` 09:30–16:00 New York, `session.sydney` 10:00–16:00 Sydney. | Common market convention; DST handled by tz. | decided | `stdlib/data-and-trading.md` §3.3 |
| 1.42 | Accept `oversize` (`reject` default, `cap`, `split`) and `trigger` for `stop_limit`; the `price`/`trigger` relation follows the broker's rule, checked before sending. | Needed for real order types. | decided | `stdlib/data-and-trading.md` §4.2 |
| 1.43 | Add `kind = cancelled` to `TradeEvent`; OCO cancellation sends `cancelled` with `cause = "oco_cancel"`. `cause = "external"` marks user or broker changes and may accompany `closed`, `modified` or `cancelled`; every other cause maps to exactly one `kind`. | Clearer than overloading `modified`. | decided | `stdlib/data-and-trading.md` §4.9, §9.4 |
| 1.44 | Risk gate: `tz` default UTC; `close_at_end` supported; missing news data blocks new entries; `max_consecutive_losses` blocks entries only; a position without SL counts its full margin in `max_portfolio_risk`; the 14-step check order is normative; exit orders always pass the gate. | Fail closed for entries, never trap a user in a position. | decided | `stdlib/data-and-trading.md` §8.1, §8.3 |
| 1.45 | Event priority: `on_trade`, then `on_tick`, then `on_bar` (smaller timeframe first), then `on_timer`. Checkpoints every 500 bars and on shutdown; a catch-up phase replays missed bars without sending orders. | Deterministic ordering and safe restarts. | decided | `stdlib/data-and-trading.md` §9.3, §9.5 |
| 1.46 | `alert` webhooks may not target known broker order endpoints (blocklist maintained by TradeGlot). Rate limits are the same at every resource level. | Alerts are not an order channel; limits are for safety, not for selling. | decided | `stdlib/data-and-trading.md` §10.3–10.4 |
| 1.47 | Drawing: `plot*` in an `expert` only inside `on_bar` of the chart timeframe; negative `offset` is forbidden in `strategy` and `expert`; objects drawn on past bars are tagged "late". | No misleading backdated signals. | decided | `stdlib/data-and-trading.md` §11.1, §11.8 |
| 1.48 | Default pip rules: forex 10 × point (JPY pairs 0.01), gold 0.10, silver 0.01, indices 1.0, crypto = tick size (with a warning). `symbol_info().pip` always wins. | Sensible defaults, broker data authoritative. | decided | `stdlib/data-and-trading.md` §7.5 |
| 1.49 | Re-confirm live trading after a package version change, input change, broker change, kill switch, or 30 days without running. | Live money needs fresh consent. | decided | `stdlib/data-and-trading.md` §12.1 |
| 1.50 | Custom ML features declare `ml.features.spec(name, version, inputs, params)`; the hash covers the spec plus the source of the function that computes it. | Detects train/serve skew. | decided | `stdlib/ml-and-testing.md` §2.9 |
| 1.51 | `split = blocks(5, oos = [2, 4])` is supported; `commission.tiered` uses monthly traded notional, tiers applied marginally. | Common in prop and exchange fee schedules. | decided | `stdlib/ml-and-testing.md` §6.3, §6.7 |
| 1.52 | `realtime_sim` tick order inside an M1 bar: open, then the extreme nearer to open, then the other extreme, then close (MT5 "OHLC on M1" convention). | Matches MT5 Strategy Tester for converted EAs. | decided | `stdlib/ml-and-testing.md` §6 |
| 1.53 | **Local runs (desktop, browser) use the level 3 compute limits of spec §13.** The compiler always emits `cost` (1.2); replay logs (1.3) of local runs are local files the user controls; local runs keep 5,000 closed trades (3.9); paper-trading checkpoints (3.14) are capped at 128 MB. | A local run uses no server capacity. | decided | spec §13; this log |
| 1.54 | **Matrix and map additions for Pine v6 parity:** `matrix.copy`, `fill`, `add_row`, `add_col`, `remove_row`, `remove_col`, `swap_rows`, `swap_cols`, `reshape`, `reverse`, `submatrix`, `concat`, `sort`, `trace`, `pow`, `kron`, `rank`, `pinv` (rank-deficient input is an error, no SVD), `min`, `max`, `median`, `mode`, ten `is_*` checks with exact comparison, and `matrix.eigen_sym` (cyclic Jacobi, row-order pairs, at most 50 sweeps, descending values, unit vectors with the first non-zero component positive); `map.set_all`. Replaces the plan in 1.33. | Common in published Pine scripts; every algorithm is fixed so results are identical bit for bit. | decided | `stdlib/core.md` §8, §9.1–9.3 |
| 1.55 | **`linefill` and object lists:** `linefill.new(l1, l2, color)`, `set_color`, `get_line1`, `get_line2`, `delete` (500 alive, deleted with either line, one fill per line pair); `label.all()`, `line.all()`, `box.all()`, `polyline.all()`, `linefill.all()`, `table.all()` return copies, oldest first. | Display parity with Pine; no effect on orders. | decided | `stdlib/data-and-trading.md` §11.7 |
| 1.56 | **Session ends and extended hours:** `session.is_last_bar(s)` is decided from the bar's own `time_close` (no look-ahead); `session.is_premarket(s)` and `session.is_postmarket(s)` are `false` on data without extended-hours bars and on 24/7 symbols. | Pine scripts use them for end-of-day exits; the definitions avoid reading the next bar. | decided | `stdlib/data-and-trading.md` §3.2 |
| 1.57 | **Trade record fields:** `ClosedTrade` adds `pnl_pct`, `mae_pct`, `mfe_pct`, `entry_bar_index`, `exit_bar_index`, `exit_id`; `Position` adds `mfe_pct`, `mae_pct`, `entry_bar_index`; `Stats` adds `avg_trade`, `avg_trade_pct`, `avg_win_pct`, `avg_loss_pct`, `max_runup`, `max_runup_pct`, `max_qty_held`, `max_qty_held_long`, `max_qty_held_short`. Percents are relative to the entry value. | Pine strategies read these at run time; computing them by hand in every script invites mistakes. | decided | `stdlib/data-and-trading.md` §5.1, §5.4, §5.5 |
| 1.58 | **Chart type values:** `chart.is_standard` converts to `true` and the other `chart.is_*` types to `false`, because Glot programs run only on standard time-based bars (non-standard bars stay `GLT-C0103`). Fundamental data (`dividends.*`, `earnings.*`, `syminfo` company fields) stays `GLT-C0102`, footprint data `GLT-C0309`, OCA groups and margin liquidation `GLT-C0401`. | Records which Pine names are out of scope on purpose, so coverage counts can show them apart from gaps. | decided | `stdlib/compatibility.md` §1.7, §6 |
| 1.59 | **Viewer theme colors:** `color.text` (dark `#D1D4DC`, light `#131722`) and `color.background` (dark `#131722`, light `#FFFFFF`) are drawn in the viewer's theme when passed unchanged to a drawing argument; every color function and comparison reads them as their dark-theme value, so results never depend on the theme. Pine `chart.fg_color` and `chart.bg_color` convert to them. | Converted scripts write labels in `chart.fg_color`; a fixed color is unreadable on the other theme, and drawing is the only place the theme may matter. | decided | `stdlib/core.md` §6.1 |
| 1.60 | **Pending orders on bar and tick data:** backtests and paper trading walk a price path per bar (`fill = pine`: open, nearer extreme, other extreme, close, `low` first on a tie, joined by segments; `fill = mt5`: ticks, simulated ticks joined by segments). Buy orders compare `ask`, sell orders `bid`; limit fills at its level or better, stop at its level or worse on a gap (with adverse slippage); `stop_limit` becomes a limit when its trigger is reached (`Order.triggered`). Orders become active from the next path point after the run that placed them. At one point, exits go before entries, then by `order_id`; SL wins a tie with TP; an entry's SL/TP are checked on the rest of the same path; an OCO fill cancels the group at once. With `fill = pine` an order takes part in a bar only if its expiry is at or after the bar's `time_close`. | One deterministic rule for every order type that matches TradingView with spread 0 and MT5's tick model, and never fills on the bar that created the order. | decided | spec §9.4; `stdlib/data-and-trading.md` §4.17, §5.3 |
| 1.61 | **When order changes take effect:** `trade.*` calls apply in call order; modify and cancel may target an order placed earlier in the same run. In backtests they take effect from the next path point; live, when the broker confirms. `orders`, `position`, `positions` are snapshots taken when a run starts, so changes show in the next run; an order leaves `orders` when it fills in full, is cancelled, expires or is rejected. | The program sees one consistent state per run in backtest, paper and live. | decided | `stdlib/data-and-trading.md` §4.18, §5.3 |
| 1.62 | **`trade.modify` fields:** positions accept `sl`, `tp`, `trailing`, `break_even`, `max_slippage`; pending orders also `price`, `size`, `expiry`, and `trigger` before a `stop_limit` triggers; a partly filled order cannot change `size` or `trigger`. Anything else is rejected with new code `GLT-R2111`. A modify is checked in full before any value is applied; a modify that changes nothing emits no event and no message. | Clear, all-or-nothing changes; side, type and id changes need a new order. | decided | `stdlib/data-and-trading.md` §4.13; `stdlib/error-codes.md` |
| 1.63 | **`data.intrabar`:** a lower-timeframe bar belongs to the program bar during which it closes; only closed bars are returned (mid-bar: those closed so far); missing source bars are not filled in, and the array is empty, never `na`. In an `expert` the current bar is the enclosing `on_bar` timeframe's bar, or the forming chart bar elsewhere. | Every lower bar appears exactly once, with no look-ahead, even when the timeframes do not divide evenly. | decided | `stdlib/data-and-trading.md` §2.2 |
| 1.64 | **Timers:** declared only by `on_timer(every = d)` with a constant whole-second `every` of at least 1 second (`GLT-E0210`); fires at epoch-aligned moments (`T mod every == 0`, UTC) after `on_init`; backtests use the data clock, paper and live the runtime clock; several missed due moments merge into one firing for the latest one. Simulated ticks have `volume` and `last` `na`. | Start-time independent schedules; bounded work on bar-only data. | decided | `stdlib/data-and-trading.md` §9.2 |
| 1.65 | **Trade event payloads and order:** a table fixes which `TradeEvent` fields are set for each `kind`; with `fill = pine` event `time` is the bar's `time`; events found on one bar's price path are delivered in path order, exits before entries at one point, then by `order_id`, in `on_trade` and in `trade.events` alike. | Handlers and converted code can rely on fields being present. | decided | `stdlib/data-and-trading.md` §9.3, §9.4, §5.6 |
| 1.66 | **Libraries and imports:** `import "owner/name"`; `@1`, `@1.2`, `@1.2.3` mean compatible versions below the next major (below 1.0, below the next minor); the highest version satisfying every requirement in the build is chosen and locked in `glot.lock`; one version per library per build. Names only through the alias (default: last path part); no re-export. Libraries export `fn`, `const` and types and hold no `input`, `risk`, `on_*`, `each` or statements. New codes `GLT-E1101` to `GLT-E1106` (not found, cycle, not exported, alias clash, version conflict, forbidden item). | Reproducible builds and predictable names without a package manager in the language. | decided | spec §11.1; `stdlib/error-codes.md` |
| 1.67 | **Class methods and interfaces:** a `fn` in a class body with `self` first is a method, without `self` an associated function (`Class.f()`); fields only through `self.`; no overloading. Stateful methods keep state per call site, not per object. Interface conformance needs the same name and exactly equal parameter and return types (units included); a call through an interface uses the interface's defaults. New codes `GLT-E0224` (not implemented) and `GLT-E0225` (misplaced `self`, duplicate member name). | Gives implementers one dispatch and state rule that keeps `GLT-E0201` meaningful. | decided | spec §4.5; `stdlib/core.md` §10.2, §10.4 |
| 1.68 | **Export of `fill = pine` strategies to MQL5:** keep MT5 market fills; do not emulate the next-bar-open fill in the EA. Level `approx`, and the report lists the difference (`GLT-W1301`). | Live behavior of an EA must look normal to MT5 users; the backtest difference is stated. | decided | `stdlib/export.md` §1 |
| 1.69 | **`map` export keeps insertion order:** MQL5 and MQL4 use the `GlotRuntime.mqh` helper map (level `helper`), not `CHashMap`; Pine v6 uses its native `map` if conformance confirms insertion order (2.31), otherwise the helper. | Glot defines iteration as insertion order (`stdlib/core.md` §8). | decided | `stdlib/export.md` §1, §3 |
| 1.70 | **`test` blocks are not exported in 1.0;** the export report lists them. | A second check script per target is extra work with little use before 1.0. | decided | `stdlib/export.md` §0, §1 |
| 1.71 | **cTrader (cBot, C#) and NinjaScript are out of scope for 1.0;** revisit once more broker platforms are supported. | Pine v6, MQL5 and MQL4 cover the converter's sources. | decided | `stdlib/export.md` |

## Group 2: numeric behaviour to verify

All items: **default as written in the stdlib; must be verified numerically in the reference implementation's conformance suite before 1.0.** Status for every row: verify.

| ID | Item | Source |
| --- | --- | --- |
| 2.1 | MT5 `iADX` smoothing and seed bar; how close `iADXWilder` is to `style = pine`. | `stdlib/ta.md` |
| 2.2 | `ta.alma` `floor` default in Pine v6 (Glot: `floor_m = true`). | `stdlib/ta.md` |
| 2.3 | `ta.pivothigh` / `pivotlow` ties (Glot: left strict, right non-strict). | `stdlib/ta.md` |
| 2.4 | MT5 `iFractals` equal-high patterns. | `stdlib/ta.md` |
| 2.5 | Ichimoku displacement: MT5 26 vs TradingView 25. | `stdlib/ta.md` |
| 2.6 | MT5 Parabolic SAR initial trend, first bar, two-bar clamp. | `stdlib/ta.md` |
| 2.7 | MT5 `iTriX` denominator and ×100 factor. | `stdlib/ta.md` |
| 2.8 | MT5 KAMA/AMA and VIDYA seed values. | `stdlib/ta.md` |
| 2.9 | Pine `ta.rising` / `ta.falling` definition; `ta.cross` on touch. | `stdlib/ta.md` |
| 2.10 | `ta.highestbars` / `lowestbars` ties (Glot: most recent bar). | `stdlib/ta.md` |
| 2.11 | `na` inside `ta.highest` / `lowest` windows (Glot: `na`). | `stdlib/ta.md` |
| 2.12 | Zero denominators in CCI, Stochastic, WPR, MFI (Glot: `na`). | `stdlib/ta.md` |
| 2.13 | `ta.iii` zero denominator (Glot: contribution 0). | `stdlib/ta.md` |
| 2.14 | `ta.nvi` / `ta.pvi` start value in Pine. | `stdlib/ta.md` |
| 2.15 | Pivot points: far levels of `traditional`, `classic`, `camarilla`; `woodie` PP. | `stdlib/ta.md` |
| 2.16 | `ta.percentile_linear_interpolation` variant. | `stdlib/ta.md` |
| 2.17 | `ta.percentrank` window and comparison. | `stdlib/ta.md` |
| 2.18 | `ta.hma` rounding of `len/2` and `sqrt(len)`. | `stdlib/ta.md` |
| 2.19 | `ta.stochrsi` vs TA-Lib `STOCHRSI` (compare `fast` only). | `stdlib/ta.md` |
| 2.20 | MT5 `ta.gator` lower-histogram colour rule. | `stdlib/ta.md` |
| 2.21 | `ta.frama` odd `len` (MT5 allows, Glot rejects) and flat windows. | `stdlib/ta.md` |
| 2.22 | `ml.features.rank` vs Pine `ta.percentrank` (no direct cross-check). | `stdlib/ml-and-testing.md` |
| 2.23 | Overnight swap conventions per venue (triple Wednesday, `SWAP_MODE`). | `stdlib/ml-and-testing.md`; `stdlib/compatibility.md` |
| 2.24 | Python SDK names and ONNX exporter versions (`skl2onnx`, `onnxmltools`, `torch.onnx`). | `stdlib/ml-and-testing.md` |
| 2.25 | MT4/MT5 `iATR` (simple average of TR) and `iMomentum` (ratio × 100) vs Pine. | `stdlib/compatibility.md` |
| 2.26 | Warm-up of `iRSI`, `iStochastic`, `iStdDev`, `iEnvelopes`, DEMA/TEMA, `iMAOnArray`. | `stdlib/compatibility.md` |
| 2.27 | Sign of `ma_shift` / `bands_shift` when reading values. | `stdlib/compatibility.md` |
| 2.28 | Rare Pine parameters listed from memory (`input.enum`, `ta.dc`, `request.footprint`, some `strategy.*`, 9,000-trade limit of `closedtrades`, `ticker.modify`, `request.quandl`). | `stdlib/compatibility.md` |
| 2.29 | `lookahead_on` handling inside `indicator` with the "look-ahead" label. | `stdlib/compatibility.md` |
| 2.30 | Rows marked "verify" in the conversion tables: `pyramiding`, Pine `math.round`, v6 `strategy.exit` and margin, MQL4 `OrderProfit`, `DEAL_ENTRY`, `MarketInfo(MODE_LOW/HIGH)`, MQL4 `WebRequest`, Pine v4 `group`/`inline`. | `stdlib/compatibility.md` |
| 2.31 | Exporter targets in Pine v6: current limits (request calls, plots, loop time, compile size), the Pine built-ins whose formula equals Glot's, and `map` iteration order (decision 1.69). | `stdlib/export.md` §1, §2 |

## Group 3: provisional numbers

All items: **accepted as provisional defaults; measure with early developers before 1.0.** Status for every row: provisional. Items 3.8, 3.10, 3.11 and 3.12 concern live trading or hosted alerts and are measured later, once those features exist.

| ID | Default | Source |
| --- | --- | --- |
| 3.1 | ML step-cost constants per operator; warning at 25% of the step limit. | `stdlib/ml-and-testing.md` §1.6 |
| 3.2 | Test limits: 10 s per test (max 60), 200,000 bars, 120 s per suite, 1,000 cases per `forall`. | `stdlib/ml-and-testing.md` §4.6–4.7 |
| 3.3 | `log` limits: 20 lines per bar, 500 bytes per line, ring buffer 5,000, 100,000 lines per session. | `stdlib/ml-and-testing.md` §6.1 |
| 3.4 | Replay checkpoint every 500 bars. | `stdlib/ml-and-testing.md` §5.1 |
| 3.5 | `repaint_check` warn/fail thresholds with `calc_on = tick`. | `stdlib/ml-and-testing.md` §6.6 |
| 3.6 | Singularity threshold for `inverse` / `solve`: `n × epsilon × max|a|`. | `stdlib/core.md` §9 |
| 3.7 | Max string 1,000,000 code points; max array 100,000 elements. | `stdlib/core.md` §4, §7 |
| 3.8 | Trailing step `max(tick_size, 1% of initial SL distance)`; at most one modify per second per position. | `stdlib/data-and-trading.md` §4.6 |
| 3.9 | Closed trades kept in VM memory: 5,000 (level 1: 1,000). | `stdlib/data-and-trading.md` §5.4 |
| 3.10 | Kill-switch close retry: every 1 s, up to 10 times. | `stdlib/data-and-trading.md` §8.4 |
| 3.11 | Event queue max 1,000; ticks dropped when `on_tick` falls behind. | `stdlib/data-and-trading.md` §9.3 |
| 3.12 | `alert` rate limits: 15/min, 120/h, 1,000/day; webhooks 60/min. | `stdlib/data-and-trading.md` §10.3 |
| 3.13 | Drawing limits: 64 `plot*`, 100 `polyline`, tables 20 × 50 (1,000 cells), 32 `hline`/`fill`, 8 `bgcolor`/`barcolor`. | `stdlib/data-and-trading.md` §11.2, §11.7 |
| 3.14 | Checkpoint size capped at the resource level's memory limit (64, 128, 512 MB). | `stdlib/data-and-trading.md` §9.5 |


## Resolved during consolidation (reference)

| ID | Item |
| --- | --- |
| 0.1 | `a..b` is half-open; `a..=b` includes `b`; Pine `for i = 0 to n` becomes `for i in 0..=n`; `forall(seed in 1..=100)`. |
| 0.2 | No `any`, `record` or `block` types: anonymous struct `{name: value}`, `map<string, InputValue>`, lambda `|| { ... }`. |
| 0.3 | Recursive functions hold the previous value across a mid-series `na` (rule R); `compat.pine` reproduces Pine. |
| 0.4 | `backtest` is not a keyword: API `backtest.config(...)` and `[backtest]` in `glot.toml`. |
| 0.6 | `GLT-E1002` = missing `reason`; test errors are `E1006`–`E1009`. |
| 0.7 | All error codes live in one registry: [error-codes.md](error-codes.md). |
| 0.8 | Shared types `Bars` and `chart` are defined once (`data-and-trading.md` §2.1); `volume` is unitless, so volume functions in `ta` return unitless values (`force`, `bwmfi` return `dist`). `Style`, `MaMethod`, `PriceField`, `Period`, `PivotKind` are defined in `ta.md`. |
| 0.9 | `int / int` always yields `float` (`int` division by 0 is `GLT-E0214`). |
| 0.10 | `var` and program-level variables of an `expert` are checkpointed across restarts (no `state.save`). |

Totals: group 1: 58 decided · group 2: 30 verify · group 3: 14 provisional.
