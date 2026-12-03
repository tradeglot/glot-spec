# Conversion tables for the converter: Pine, MQL5, MQL4 to Glot 0.2: 2. Pine v4 to v5: the part the converter upgrades itself

Part of [compatibility.md](../compatibility.md) (index, conventions and contents).

## 2. Pine v4 to v5: the part the converter upgrades itself

The converter runs this upgrade step first (like TradingView's upgrade tool), then converts v5. The report records every change. Pine v3 and below: reports `GLT-C0201` and asks the user to open the script in TradingView and upgrade it to v4/v5 first (to verify whether v3 support is needed).

| Pine v4 | Pine v5 | Note | Use |
| --- | --- | --- | --- |
| `//@version=4` | `//@version=5` | First line | `native` |
| `study(...)` | `indicator(...)` | Same parameters | `native` |
| `security(sym, res, expr, ...)` | `request.security(sym, tf, expr, ...)` | Parameter name `resolution` becomes `timeframe` | `native` |
| `resolution` (parameter of `study`, `security`) | `timeframe` | | `native` |
| `input(14, minval = 1)` (inferred type) | `input.int(14, minval = 1)` | Type inferred from the value; a float becomes `input.float` | `native` |
| `input(true)` | `input.bool(true)` | | `native` |
| `input("a", options = [...])` | `input.string("a", options = [...])` | | `native` |
| `input(type = input.integer, ...)` | `input.int(...)` | `input.integer` becomes `input.int` | `native` |
| `input(type = input.float, ...)` | `input.float(...)` | | `native` |
| `input(type = input.bool, ...)` | `input.bool(...)` | | `native` |
| `input(type = input.string, ...)` | `input.string(...)` | | `native` |
| `input(close, "Source", type = input.source)` | `input.source(close, "Source")` | | `native` |
| `input(type = input.resolution, ...)` | `input.timeframe(...)` | | `native` |
| `input(type = input.session, ...)` | `input.session(...)` | | `native` |
| `input(type = input.symbol, ...)` | `input.symbol(...)` | | `native` |
| `input(type = input.color, ...)` | `input.color(...)` | | `native` |
| `input(type = input.price, ...)`, `input.time` | `input.price(...)`, `input.time(...)` | | `native` |
| `sma(close, 20)`, `ema`, `wma`, `rma`, `rsi`, `macd`, `stoch`, `atr`, `tr`, `highest`, `lowest`, `change`, `mom`, `roc`, `crossover`, `crossunder`, `barssince`, `valuewhen`, `cum`, `rising`, `falling`, `stdev`, `correlation`, `linreg`, `cci`, `mfi`, `sar`, `swma`, `vwma`, `hma`... | `ta.sma(...)`, `ta.ema`, ... | Functions without a prefix become `ta.*` (§1.8) | `native` |
| `abs`, `max`, `min`, `round`, `floor`, `ceil`, `sqrt`, `pow`, `exp`, `log`, `log10`, `sin`, `cos`, `sign`, `avg`, `sum` | `math.abs`, `math.max`, ... | `math.*` | `native` |
| `tostring`, `tonumber` | `str.tostring`, `str.tonumber` | | `native` |
| `iff(cond, a, b)` | `cond ? a : b` | `iff` was removed in v5 | `native` |
| `nz`, `na`, `fixnan` | Unchanged | | `native` |
| `transp = 70` (parameter of `plot`, `bgcolor`, `fill`...) | `color.new(color, 70)` | The `transp` parameter was removed; transparency goes into the color (direction flips in Glot: §0) | `native` |
| `heikinashi(tickerid)`, `renko(...)`, `kagi(...)`, `linebreak(...)`, `pointfigure(...)` | `ticker.heikinashi(...)`, `ticker.renko(...)`... | §1.5 | `native/compat/none` |
| `tickerid`, `ticker`, `mintick`, `pointvalue`, `currency`, `basecurrency`, `period`, `type` (standalone variables) | `syminfo.tickerid`, `syminfo.ticker`, `syminfo.mintick`, `syminfo.pointvalue`, `syminfo.currency`, `syminfo.basecurrency`, `timeframe.period`, `syminfo.type` | Global variables get a prefix | `native` |
| `isintraday`, `isdaily`, `isweekly`, `ismonthly`, `isdwm`, `isseconds`, `multiplier` | `timeframe.isintraday`, ... | | `native` |
| `session.*`, `time`, `year` ... | Unchanged, or `session.*` with a prefix | Time variables keep their names | `native` |
| `color.new` unchanged; `red`, `green`, `blue`... (v3) | `color.red`... | v4 already has the `color.` prefix | `native` |
| `plot(style = plot.style_line)`, `shape.*`, `location.*`, `size.*` | Unchanged | | `native` |
| `strategy.*`, `label.*`, `line.*`, `box.*`, `table.*` | Unchanged | | `native` |
| `varip` | Unchanged | Already in v4 | `native` |
| `tooltip`, `inline`, `group` | Unchanged | v4 has `group`/`inline` only from a later version (verify in conformance, decision 2.30) | `native` |
| `study(..., max_bars_back = n)` | `indicator(..., max_bars_back = n)` | | `native` |
| `security(..., lookahead = true)` | `request.security(..., lookahead = barmerge.lookahead_on)` | `true`/`false` become `barmerge` constants | `native` |
| `security(..., gaps = true)` | `request.security(..., gaps = barmerge.gaps_on)` | | `native` |
| Old `tickerid(...)` (to verify) | `ticker.new(...)` or `syminfo.tickerid` | | `native` |

v5 to v6 differences that the converter records in the report (not part of the v4 upgrade):

| v6 change | Handling | Use |
| --- | --- | --- |
| `bool` no longer has `na` | A `bool` `na` becomes `false`; conditions that relied on `na(bool)` are flagged | `native` |
| The `when` parameter of `strategy.*` was removed | Already `if (when) trade...`; if v5 used `when = cond`, change to `if cond { ... }` | `native` |
| `and`/`or` evaluate lazily | Same as Glot (§1.4) | `native` |
| `dynamic_requests` on by default | `data.series` is dynamic; the number of calls is limited by resource level (spec §13) | `native` |
| Margin calculation, `strategy.exit` (verify in conformance, decision 2.30) | The report lists the differences when comparing against the original | `compat` |

---
