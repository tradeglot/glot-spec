# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.3: 6. Non-convertible list and error messages

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 6. Non-convertible list and error messages

The converter stops converting that line, marks its location in the report, and continues with the rest so the user can see how much is automatic. The `GLT-Cxxxx` codes are converter codes (proposed), separate from the compiler codes `GLT-Exxxx`. `{line}`, `{name}`, `{file}` are filled in at display time. Messages are written for the user and each has a fix hint.

| Code | Kind | Example source | Message | Hint |
| --- | --- | --- | --- | --- |
| `GLT-C0101` | Function or variable with no equivalent | `ResourceCreate`, `TerminalInfoString`, `chart.bg_color`, `SeriesInfoInteger`, `SymbolsTotal` | Line {line}: `{name}` does not exist in Glot 0.3 and the converter cannot replace it. | Remove the line if it only serves display, or rewrite it with the native Glot API; see compatibility.md |
| `GLT-C0102` | Fundamental, economic, dividend, earnings, split data | `request.financial`, `request.economic`, `request.dividends`, `request.earnings`, `request.splits`, `request.seed`, `syminfo.sector`, `syminfo.industry`, `syminfo.employees`, `syminfo.recommendations_*`, `syminfo.target_price_*`, `dividends.*`, `earnings.*` | Line {line}: `{name}` uses data beyond the price chart that Glot 0.3 does not yet provide. | Turn the data into a user-entered `input`, or wait for the matching `TG:...` source |
| `GLT-C0103` | Non-standard chart | `ticker.renko`, `ticker.kagi`, `ticker.linebreak`, `ticker.pointfigure` | Line {line}: chart `{name}` is not time-based, so it does not exist in Glot. | Use standard bars, or build Renko blocks from bars in Glot code |
| `GLT-C0201` | Pine version too old | `//@version=3` and below | Pine version {version} is too old to convert directly. | Upgrade to v5 in TradingView, then convert again |
| `GLT-C0301` | UI event | `OnChartEvent`, `ChartEvent`, the `OBJECT_CLICK` event | Line {line}: `{name}` handles user actions on the chart; Glot runs without a UI. | Turn the action into an `input` |
| `GLT-C0302` | Files, network, database | `FileOpen`, `FileWrite`, `WebRequest`, `Socket*`, `DatabaseOpen` | Line {line}: `{name}` reads or writes files or calls the network. Glot does not allow it (deterministic, safe). | Bring data in with `data.*` or a `.glotpkg` data package; do not call outside services |
| `GLT-C0303` | DLL and binary code | `#import "x.dll"`, `#import "x.ex5"` | Line {line}: calling external binary code `{file}` is not supported. | Rewrite that part in Glot |
| `GLT-C0304` | Custom indicator with no source | `iCustom(..., "name")` with an `.ex4`, `.ex5` file | Line {line}: indicator `{name}` has no source and cannot be converted. | Provide the `.mq4`, `.mq5` source to convert, or use an equivalent indicator in `ta` |
| `GLT-C0305` | Global variable shared between programs | `GlobalVariableSet/Get` used to exchange data with another EA | Line {line}: global variable `{name}` is shared between programs; in Glot each program is isolated. | Merge the programs. For use inside a single program: automatically changed to `var` with a warning |
| `GLT-C0306` | Waiting and system clock | `Sleep`, `GetTickCount`, `TimeLocal` | Line {line}: `{name}` depends on a real clock or real waiting; Glot is deterministic. | Use `on_timer(every = ...)` for waiting, `time` and `timenow` for time |
| `GLT-C0307` | Function pointer, macro, `typedef` | `#define F(x) ...`, `typedef`, function pointers | Line {line}: construct `{name}` does not exist in Glot (no pointers, no function macros). | Write it as an `fn` or `interface` |
| `GLT-C0308` | Complex class structure | `dynamic_cast`, the `CExpert` framework, multi-level abstract classes that cannot be flattened | Line {line}: class tree `{name}` is too complex to flatten automatically. | Keep one `class` with an `interface`; write the rest by hand |
| `GLT-C0309` | Depth of market, bulk ticks | `OnBookEvent`, `MarketBookGet`, `CopyTicks`, Pine `request.footprint`, `footprint.*`, `volume_row.*` | Line {line}: `{name}` needs order book data or bulk historical ticks; not yet supported. | Use bars at the smallest available timeframe |
| `GLT-C0310` | Chart UI controls | `OBJ_BUTTON`, `OBJ_EDIT`, `OBJ_CHART`, `CAppDialog` control panels | Line {line}: UI control `{name}` cannot be converted; only drawing objects for viewing convert. | Turn it into an `input` |
| `GLT-C0311` | Chart control and program-to-program communication | `ChartOpen`, `ChartApplyTemplate`, `ChartIndicatorAdd`, `EventChartCustom` | Line {line}: `{name}` controls the chart or another program. | Drop it; configure the timeframe and code in the package |
| `GLT-C0312` | Order operations out of scope | `OrderCloseBy`, `TRADE_ACTION_CLOSE_BY`, reading/modifying another EA's orders by magic | Line {line}: operation `{name}` does not exist in Glot (each program sees only its own orders). | Close the two positions with `trade.close`; do not control another program's orders |
| `GLT-C0401` | Pine/MT strategy feature that does not exist | `oca_name`, `close_entries_rule`, `calc_on_order_fills`, `strategy.margin_liquidation_price`, `strategy.default_entry_qty`, `strategy.opentrades.capital_held`, `strategy.oca.*`, `OnTester` | Line {line}: `{name}` belongs to a trading model that Glot 0.3 does not have. | See the matching section in compatibility.md to rewrite it; a feature request can be filed (see [decisions.md](../decisions.md)) |
| `GLT-C0402` | One-shot script | `OnStart()` | A script-type program (`OnStart`) does not exist in Glot. | Convert to an `expert` with `on_init` doing the work, or use an outside tool |
| `GLT-C0403` | Unsupported language | Code that is not Pine or MQL (EasyLanguage, NinjaScript, cTrader cBots) | The source language is not yet supported. | Not yet available; convert by hand or use AI to rewrite (the code still goes through tests and approval like any other code) |

Warnings (convertible but with different meaning), codes `GLT-Wxxxx` (proposed):

| Code | When | Message |
| --- | --- | --- |
| `GLT-W0201` | Position reversal, `[i]` changed by moving to `on_bar`, `MODE_SPREAD`/missing spread data, `iATR`/`iMomentum` formula differs from Pine. No longer raised for `process_orders_on_close` or `strategy.close(immediately = true)` (decision 1.10) | Line {line}: behavior changed relative to the original; details in the report. |
| `GLT-W0202` | `lookahead` changed to `off` | Line {line}: the original looked ahead at future data; backtest results will differ and will be more realistic (lower). |
| `GLT-W0203` | A `tz` must be chosen | Line {line}: the original uses broker server time; choose a time zone for `time.*` or `session(...)`. |
| `GLT-W0204` | Random numbers | Line {line}: `math.random(seed)` gives a different sequence than `{name}` in the original. |
| `GLT-W0205` | `ticker.heikinashi` or other non-standard bars in `request.security` (decision 1.13) | Line {line}: non-standard bars are a known repaint source; orders do not use real prices. |
| `GLT-W0301` | Fixed size `lots` | Already in spec §14. |

General error rules:

1. A line that cannot be converted is never dropped silently; every dropped line must be in the report with an error code.
2. If the non-convertible part decides orders (for example `iCustom` decides the entry condition), the whole program is marked "cannot run" and cannot be published to the marketplace; if it is display only, the program runs with a warning.
3. AI-assisted rewrite (decision 1.15): AI may rewrite parts the converter cannot translate. The output is marked "AI-assisted", must pass the same conformance checks, and the conversion report lists every AI-written line. A program converted with AI (instead of the rule-based converter) still goes through the same steps, `test`, an honest backtest, and the user's confirmation step. AI never places real-money orders on its own authority (data-and-trading §12.2).

---
