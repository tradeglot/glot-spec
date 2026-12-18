# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing: 2. `data`: data, symbols, symbol info, look-ahead protection

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 2. `data`: data, symbols, symbol info, look-ahead protection

The bare names `symbol_info(...)` and `session(...)` can also be written with the prefix: `data.symbol_info(...)`, `data.session(...)` (spec §15); both forms mean the same. `core.md` and `compatibility.md` may use either.

### 2.1 `data.series`: bars of another symbol or timeframe

```
fn data.series(
    symbol:    symbol,
    tf:        timeframe = timeframe,
    lookahead: LookaheadMode = off,       // off | on
    gaps:      GapMode = off,             // off | on
    adjust:    AdjustMode = auto          // auto | none | splits | dividends
) -> Bars
   [stateful] [warmup: none] [history depth: per spec §13]
   [reference: Pine v6 request.security(symbol, tf, expr, lookahead, gaps) · MQL5 CopyRates/iClose(symbol, tf, i)/SymbolSelect]
```

The `Bars` type (a read-only struct) **is defined here, in one place only**; `ta.md` and `ml-and-testing.md` (`fixture`, `run`) refer back to this section. Every field is a `series` on the **cadence of the running program's timeframe**, meaning the same indexes `[0]`, `[1]` as `close`:

| Field | Type | Unit |
| --- | --- | --- |
| `.open .high .low .close` | `series<float<px>>` | price |
| `.hl2 .hlc3 .ohlc4 .hlcc4` | `series<float<px>>` | price |
| `.volume` | `series<float>` | unitless number |
| `.time .time_close` | `series<time>` | ms UTC; the time of the **requested timeframe's** bar (`data.series`), not the program's bar |
| `.spread` | `series<float<dist>>` | price; spread at bar close, `na` if the source has none |
| `.is_new` | `series<bool>` | `true` on the program bar at which the requested-timeframe bar has just opened with a new value |
| `.symbol` | `symbol` | Canonical symbol |
| `.timeframe` | `timeframe` | Requested timeframe |

**`chart`** is the `Bars` value of the running symbol and timeframe: `chart.close` is `close`, `chart.volume` is `volume`, and so on (§1.1). The `ta.*` functions accept `bars: Bars = chart` to read other bar columns (for example `ta.atr(14, bars = h4)` with `h4 = data.series(symbol, H4)`). The `.spread`, `.is_new`, `.symbol`, `.timeframe` fields of `chart` come from the running symbol and timeframe. `ta.heikin_ashi()` also returns `Bars`: `.spread` is `na`, `.is_new` is `true` on every bar, and `.symbol` and `.timeframe` are the same as `chart`. `volume` in `Bars` is a **unitless number** (§1.1, rule 3), with no `qty` label.

Rules:

1. **The parameters `symbol`, `tf`, `adjust` must be `simple`:** a constant, an `input`, or a loop variable `each` over a `universe`. Error `GLT-E0212` if they change per bar. Reason: the number of `data.series` calls must be countable before running (§2.5).
2. **Call on every bar, at the top level** (not inside `if`, `match`, loops, except in an `each` block). This is a stateful function: violating this is `GLT-E0201`.
3. **`gaps`:** `off` (default) keeps the most recently closed timeframe-bar value until a new timeframe bar arrives (forward fill). `on` returns `na` on every program bar except the bar at which the new timeframe value just appeared. Also used for other symbols that have fewer bars than the chart (`align` in the `universe` block only changes the basket default).
4. **`adjust`:** meaningful only for equity symbols (`TG:EQ:*`). `auto` = `splits` for equities, `none` for other symbols. `dividends` also adjusts for dividends. Adjusted prices apply to **history** only. When a stock split occurs during a run, the runtime re-adjusts history at the next bar, re-runs indicator warm-up, and writes one line to the replay log. Open positions keep the broker's quantities and prices; `on_trade` receives `kind = modified` with `cause = "corporate_action"` (decision 1.39).
5. **Timeframe smaller than the program's** (for example running `H1`, requesting `M5`): returns the **last** closed `M5` bar at the moment the `H1` bar closes. To get all `M5` bars inside the `H1` bar use `data.intrabar` (2.2).
6. **Timeframe equal to the program's:** returns the symbol's own series (another symbol) or the built-in series (same symbol).
7. **Larger timeframe:** see 2.6 (look-ahead protection).

```glot
let h4  = data.series(symbol, H4)                    // lookahead = off
let dxy = data.series("TG:IX:DXY", timeframe)        // same timeframe, other symbol
let bull = h4.close > h4.open and close > h4.high[0]
```

### 2.2 `data.intrabar` and the other read functions

```
fn data.intrabar(symbol: symbol = symbol, tf: timeframe) -> array<Bars1>
   [stateful]
```
Returns the array of smaller-timeframe `tf` bars inside the current bar, already closed, in chronological order. `Bars1` is a single bar: `open high low close volume time time_close spread` (single values, not series). Empty if `tf` is not smaller than the program's timeframe. The array holds at most 1,000 elements; beyond that, error `GLT-R0203`.

Rules (decision 1.63):

1. **Membership.** A `tf` bar belongs to the program bar during which it **closes**: `bar.time < b.time_close <= bar.time_close`. Every closed `tf` bar appears in exactly one program bar. When `tf` divides the program timeframe evenly (`M5` in `H1`), this is the same as "opens inside the bar"; otherwise the first element may have opened before `bar.time`.
2. **Only closed bars.** At bar close (`calc_on = close`, `on_bar`), the array holds every member bar. On a mid-bar tick (`calc_on = tick`), it holds the member bars closed so far; the `tf` bar still forming is never included. No look-ahead in history or live.
3. **Missing data.** Bars missing from the source are not filled in: the array is shorter, or empty when the source has no `tf` data for the bar. It is never `na`. `gaps` and `align` do not apply.
4. **Other symbols** use the same rule by time: `data.intrabar("TG:IX:DXY", M5)` holds the DXY `M5` bars that closed during the current program bar.
5. **`expert`:** the "current bar" is the bar of the enclosing `on_bar(tf)` block's timeframe; in other handlers it is the forming bar of the chart timeframe (rule 2 applies).
6. `symbol` and `tf` must be `simple` (`GLT-E0212`), and the call is stateful (top level, `GLT-E0201`), as for `data.series`.
7. **The running symbol** (decision 1.82). `symbol` defaults to the built-in `symbol`, so the running symbol is read by omitting it, `data.intrabar(tf = M5)`, or by writing it, `data.intrabar(symbol, M5)`; both mean the same. `chart` is a `Bars` value, not a symbol name, and the string `"chart"` is not a symbol (`GLT-E0221`).

```glot
let m5     = data.intrabar(tf = M5)               // running symbol: symbol omitted
let dxy_m5 = data.intrabar("TG:IX:DXY", M5)       // another symbol
```

```
fn data.available(symbol: symbol) -> bool
```
`true` if the canonical symbol exists at the broker in use (or the backtest data source) and trading is allowed. Use before `data.series` with a symbol that may not exist (§2.4).

```
fn data.has_ticks(symbol: symbol = symbol) -> bool
```
`true` if the current source has real ticks (paper trading, live, backtest with a tick file). Bars-only backtest: `false`.

### 2.3 Ticks, spread

```
fn data.tick(symbol: symbol = symbol) -> Tick?
   [reference: MQL5 SymbolInfoTick(symbol, tick) · Pine: none]
```
The latest tick. `na` when `data.has_ticks()` is `false`. Type `Tick`:

| Field | Type | Unit |
| --- | --- | --- |
| `bid` | `price` | price |
| `ask` | `price` | price |
| `last` | `price?` | last traded price; `na` for forex/CFD that lack it |
| `volume` | `float?` | unitless number; tick volume (centralized-exchange symbols) or `na` |
| `time` | `time` | ms UTC |
| `spread` | `dist` | `ask - bid` |

In a `strategy` with `calc_on = close`, `data.tick` returns the tick **at the moment the bar closes**, not a later tick.

```
fn data.spread(symbol: symbol = symbol) -> float<dist>
   [reference: MQL5 SymbolInfoInteger(SYMBOL_SPREAD) × _Point, or ask - bid · Pine: none]
```
Current spread in price terms: `ask - bid`. With no tick: uses the spread of the latest closed bar (`Bars.spread[0]`); if that is missing too, `na`.

```
fn data.spread_hist(symbol: symbol = symbol, tf: timeframe = timeframe, kind: SpreadKind = close) -> series<float<dist>>
   [stateful]
```
Spread history per bar. `kind`: `close` (at close), `avg` (average within the bar), `max` (largest within the bar). If the source has no `avg` or `max`, it returns `close` and marks `Bars.spread_kind = "close"`.

A backtest with no spread data uses the spread from the backtest configuration (fixed or modeled), and the report states "modeled spread". The program cannot change this configuration.

[reference: Pine `syminfo.*` has no spread · MQL5 `SYMBOL_SPREAD`, `SymbolInfoTick`, `CopyRates().spread`]

### 2.4 `symbol_info`: symbol information

```
fn symbol_info(symbol: symbol = symbol) -> SymbolInfo
   [reference: Pine v6 syminfo.* (mintick, pointvalue, currency, basecurrency, type, session, timezone) · MQL5 SymbolInfoDouble/SymbolInfoInteger/SymbolInfoString]
```

The `SymbolInfo` result is a struct that is immutable for the whole session unless noted otherwise. It comes from the TradeGlot catalog (`GET /v1/instruments`) combined with the real parameters of the connected broker (if any).

| Field | Type | Unit | Description | [MQL5 reference] |
| --- | --- | --- | --- | --- |
| `id` | `symbol` | | Canonical symbol, for example `TG:FX:XAUUSD` | |
| `broker_name` | `string` | | Symbol name at the connected broker, for example `XAUUSD.m`. Backtest: the name in the data source | `_Symbol` |
| `broker_names` | `map<string, string>` | | Mapping for every verified broker: key is the broker code (`"examplebroker"`), value is the symbol name. Read-only | |
| `description` | `string` | | Readable name: "Gold vs USD" | `SYMBOL_DESCRIPTION` |
| `asset_class` | `AssetClass` | | `forex`, `metal`, `crypto`, `equity`, `index`, `commodity`, `bond`, `future` | `SYMBOL_TRADE_CALC_MODE` |
| `digits` | `int` | decimal places | Number of decimal places of the price | `SYMBOL_DIGITS` |
| `tick_size` | `float<dist>` | price | Smallest price step | `SYMBOL_TRADE_TICK_SIZE` |
| `point` | `float<dist>` | price | One "point" like MQL's `_Point`: `10^-digits` | `SYMBOL_POINT` |
| `pip` | `float<dist>` | price | One pip; rules in §7.5 | (none) |
| `tick_value` | `money` | account currency | Profit or loss when price moves one `tick_size` with 1 `qty` | `SYMBOL_TRADE_TICK_VALUE` |
| `point_value` | `money` | account currency | Profit or loss when price moves 1.0 price unit with 1 `qty` (`tick_value` divided by `tick_size`). Added for `compat.pine` (Pine `syminfo.pointvalue`) | `tick_value / tick_size` |
| `contract_size` | `float` | base units per 1 `qty` | For example 100,000 (forex lot), 100 (gold, ounces), 1 (crypto, equities) | `SYMBOL_TRADE_CONTRACT_SIZE` |
| `qty_step` | `qty` | `qty` | Volume step | `SYMBOL_VOLUME_STEP` |
| `min_qty` | `qty` | `qty` | Minimum volume per order | `SYMBOL_VOLUME_MIN` |
| `max_qty` | `qty` | `qty` | Maximum volume per order | `SYMBOL_VOLUME_MAX` |
| `max_qty_total` | `qty?` | `qty` | Maximum total volume for the symbol, `na` if unlimited | `SYMBOL_VOLUME_LIMIT` |
| `currency_base` | `string` | ISO code / symbol | Base currency: `XAU`, `EUR`, `BTC` | `SYMBOL_CURRENCY_BASE` |
| `currency_quote` | `string` | | Quote currency: `USD`, `USDT` | |
| `currency_profit` | `string` | | Currency in which profit and loss are computed | `SYMBOL_CURRENCY_PROFIT` |
| `currency_margin` | `string` | | Currency in which margin is computed | `SYMBOL_CURRENCY_MARGIN` |
| `margin_long`, `margin_short` | `float` | per 1 `qty`, in `currency_margin` | Initial margin requirement for a long or short position of 1 `qty` (decision 1.14). Read-only; `na` if the broker does not report it | `SYMBOL_MARGIN_INITIAL` |
| `stops_level` | `float<dist>` | price | Minimum distance from price to SL/TP/pending order | `SYMBOL_TRADE_STOPS_LEVEL × point` |
| `freeze_level` | `float<dist>` | price | Within this distance around the price, pending orders cannot be modified or cancelled | `SYMBOL_TRADE_FREEZE_LEVEL × point` |
| `price_basis` | `PriceBasis` | | `bid` or `last` (§1.1) | |
| `volume_kind` | `VolumeKind` | | `tick` or `real` | |
| `session` | `Session` | | Exchange trading session (§3), in the exchange time zone | `SymbolInfoSessionTrade` |
| `tz` | `string` | IANA name | Exchange time zone: `America/New_York`, `Europe/London`. 24/7 symbols (crypto): `UTC` | `syminfo.timezone` |
| `is_24x7` | `bool` | | `true` for crypto | |
| `trade_mode` | `TradeMode` | | `full`, `close_only`, `long_only`, `short_only`, `disabled` | `SYMBOL_TRADE_MODE` |
| `swap_long`, `swap_short` | `float` | per `swap_mode` | Overnight fee; `na` if unavailable | `SYMBOL_SWAP_LONG/SHORT` |
| `exchange` | `string?` | | Exchange code (equities, indices) | `SYMBOL_EXCHANGE` |

Fees and spread are not in `symbol_info`: spread is in `data.spread`, and trading fees are in the broker's order declaration and in `trades.closed[i].commission`.

**Rules for mapping the canonical symbol `TG:...` to the broker symbol**

1. **Canonical form:** `TG:<class>:<symbol>` or `TG:<class>:<market>:<symbol>`. Accepted prefixes (decision 1.38):

   | Prefix | Asset class | Example |
   | --- | --- | --- |
   | `TG:FX` | Forex (and metals quoted like forex, such as `XAUUSD`) | `TG:FX:XAUUSD` |
   | `TG:CR` | Crypto | `TG:CR:BTCUSDT` |
   | `TG:EQ:<market>` | Equities | `TG:EQ:US:AAPL` |
   | `TG:IX` | Indices | `TG:IX:DXY` |
   | `TG:CM` | Commodities (spot or CFD) | |
   | `TG:FU:<exchange>:<root><month><yy>` | Futures | |
   | `TG:BD` | Bonds | |

2. **Programs use only canonical symbols.** `symbol` (the built-in variable) is the chart's canonical symbol. Raw broker symbol strings (`"XAUUSD.m"`, `"GOLD"`) in `data.series` or `trade.*` get `GLT-W0802` (except under `use compat.mql5` / `compat.mql4`, where a raw symbol is reverse-mapped to the canonical symbol at compile time if the match is unique, otherwise error `GLT-E0221`). Using raw symbols costs portability score (spec §19, 15 points).
3. **Choosing the broker symbol.** The runtime uses the mapping table in the catalog (`broker_names`) by broker and the connected **account type**. One canonical symbol may have several names at one broker (`XAUUSD`, `XAUUSD.m`). The mapping table records which name applies to which account type. If an account has several valid candidates and the table cannot tell them apart: do not guess; stop with `GLT-R0201` (reason `AMBIGUOUS`).
4. **Backtest:** the "broker" is the run's data source (data profile), with the same mapping table.
5. **When it is checked:** every canonical symbol that appears as a constant string, `input`, or `universe` is resolved **before the first bar** (preflight). A symbol not in the catalog: compile error `GLT-E0221`. A run on data with no catalog entry at all (a local data file, a `fixture`) uses the defaults of `ml-and-testing.md` §6.2 (decision 1.108). A symbol in the catalog but not sold by the broker: the session **does not start**, returning `GLT-R0201` with the symbol name and broker name. In a backtest, a `universe` symbol with no bars in the run's data range is treated the same way (spec §9.7, decision 1.79). Symbols chosen at run time (an `each` variable from a `universe` is known in advance; dynamically concatenated strings) are checked at first use.
6. **Run-time errors:** calling `data.series`, `trade.*`, `symbol_info` with a symbol that the broker does not have: the order is rejected with `GLT-R0201`; `data.series` and `symbol_info` stop the session with the same code (no guessed value is returned). Wrap in `data.available(s)` to branch gracefully, but remember `data.series` must be called at the top level (2.1): for an optional symbol, put it in an `input` and check at start-up with `on_init` (expert) or `if not data.available(...) { halt }`.
7. **Symbols not open for trading** (`trade_mode = disabled`/`close_only`) can still be read for data; `trade.buy` on a `disabled` symbol returns `GLT-R2107`.
8. **Market closed** (decision 1.103). In paper and live trading, an order that opens or increases a position while `is_market_open` is `false` (regular session, holidays, the broker's trading status, §3) is `GLT-R2107`. Backtests do not check market hours: a bar or tick in the data shows the market traded, a gap between bars is where it was closed, and an order sent on a bar takes part from the next path point (`trade` §4.17), which is the next time the market traded. A backtest gives `GLT-R2107` only from `trade_mode`, never for a closed market, so a backtest needs no exchange calendar.

```glot
let info = symbol_info()
let tick = info.tick_size                   // float<dist>
let name = info.broker_name                 // "XAUUSD.m" if the broker uses this name
```

### 2.5 `data.series` limits per resource level

Limits follow spec §13: **10 / 40 / 100** distinct `data.series` for levels 1 / 2 / 3 (running in the cloud; on the user's machine, level 3).

- Counting unit: the triple **(symbol, timeframe, `adjust`)**. A different `lookahead` or `gaps` with the same triple **does not count again**; they share the bar buffer.
- The built-in series of the running symbol and timeframe is **not** counted. `data.intrabar` and `data.spread_hist` count as one `data.series` per new triple.
- In an `each s in universe` block, each symbol in the basket counts once per timeframe used. A 50-symbol basket with one extra timeframe per symbol = 50 + 50.
- The compiler counts call sites with known parameters. Exceeding the level's limit: `GLT-E0223`; a marketplace product shows the minimum level required. Parameters that change at run time through an `input` are counted for the worst case (the largest number of `input` choices). Exceeding at run time: the session stops with `GLT-R0202`.
- The number of history bars per series is also limited (5,000 / 10,000 / 50,000). The limit only decides whether a run is possible; it does not change results (spec §13).

### 2.6 Look-ahead protection (`GLT-E0101`, `GLT-E0102`)

**Rules for `lookahead`:**

- `lookahead = off` (default): a higher-timeframe bar **appears** at program bar `b` only when it **has closed**, by the condition `htf_bar.time_close <= b.time_close`. The value `[0]` is always the most recently closed higher-timeframe bar; `[1]` is the one closed before it, and so on.
- `lookahead = on`: allowed only in `indicator`; returns the still-forming higher-timeframe bar (like Pine). The chart shows a "look-ahead" label. It can never be used to enter orders.
- `strategy`/`expert`: `lookahead = on` written directly or inferable at compile time (a constant, or an `input` whose default is `on`): error **`GLT-E0101`**.
- **`GLT-E0102`:** a value taken from a **not-yet-closed** higher-timeframe bar flows into the condition of a `trade.*` or an `on_*` handler, directly, via a library, or via an input set to `lookahead = on` (decision 1.40). Cases: (a) a `library` function uses `lookahead = on` (the "not closed" label travels with the data through the function); (b) an `input` enables `lookahead = on` and the bot user picks `on` (the runtime refuses to start); (c) reading `data.series(..., tf)` with `tf` larger than the chart's from an `indicator` and then reusing it in a `strategy`.

Example table with an `M15` chart requesting `H4` (the `H4` bars close at 04:00, 08:00, 12:00 UTC):

| `M15` bar (open – close) | `h4.close[0]` with `lookahead = off` | `h4.close[0]` with `lookahead = on` (indicator only) |
| --- | --- | --- |
| 10:15 – 10:30 | Close of the `H4` bar 04:00–08:00 (closed) | Current price of the `H4` bar 08:00–12:00 (still forming, changes every tick) |
| 11:45 – 12:00 | Close of the `H4` bar **08:00–12:00** (this bar closes exactly when the `M15` bar closes, valid) | Same value; in history, `lookahead = on` even leaks the 12:00 close from the 08:00 bar |
| 12:00 – 12:15 | Close of the `H4` bar 08:00–12:00 | Current price of the `H4` bar 12:00–16:00 |

**Correct example**

```glot
glot 0.3
strategy "Same direction as H4" (timeframe = M15, account = netting)

let h4  = data.series(symbol, H4)                  // lookahead = off by default
let up4 = h4.close > h4.open                       // latest closed H4 bar
let ema = ta.ema(close, 50)

if up4 and close crosses_over ema {
    trade.buy(size = risk_pct(1%), sl = dist.atr(14, 1.5), reason = "h4_up_pullback")
}
```

**Wrong example 1: `lookahead = on` in a strategy**

```glot
let h4 = data.series(symbol, H4, lookahead = on)   // GLT-E0101: lookahead = on in a strategy
// Fix: remove the lookahead parameter, or use an indicator if it is only for drawing.
```

**Wrong example 2: a flag driven by `input`**

```glot
input use_la = false (title = "Look ahead")
let h4 = data.series(symbol, H4, lookahead = use_la ? on : off)
// GLT-E0101 if the compiler sees that the `on` branch can be reached; if it is only known at start-up
// and the user picks true, the runtime refuses to start with GLT-E0102.
```

**Wrong example 3: taking a forming higher-timeframe bar through a composed indicator**

```glot
// an indicator exports a function that uses lookahead = on; a strategy imports it and uses it in an order condition
import "lananh/htf_tools" as ht
let lvl = ht.h4_high()                 // function returns a lookahead = on value
if close > lvl { trade.buy(...) }      // GLT-E0102: a value from an unclosed higher-timeframe bar enters trade.*
// Fix: use the version of the function without lookahead, or take [1].
```

**Two approaches that remain valid when you need "the running H4 bar"** in a strategy: build it from the smaller-timeframe data itself (`ta.highest(high, 16)` on `M15` for 16 bars = 4 hours) or use `data.intrabar`. Both use only closed bars of the program's timeframe.

**Other look-ahead protections in this module**

- `bar_state.is_last` and `last_bar_index` in `strategy`/`expert` (§1.3).
- `trades.stats`, `trades.closed`, `account.*` reflect only the current moment; there is no "end of period" data.
- `session.next_*` relies on a published schedule (session calendar, holidays), not on future prices.
- `plot(..., offset < 0)` in `strategy`/`expert` is forbidden (§11).

---
