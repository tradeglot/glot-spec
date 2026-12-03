# Glot 0.2 Standard Library: Data, Trading, Risk, Events, Drawing: 1. Built-in series and bar state

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 1. Built-in series and bar state

Available in every `indicator`, `strategy` and `expert`. They are the series of the **running symbol and timeframe**. For another symbol or timeframe use `data.series` (§2).

### 1.1 Price, volume, time

| Name | Type | Unit | Description |
| --- | --- | --- | --- |
| `open` | `series<float<px>>` | price | Bar open price |
| `high` | `series<float<px>>` | price | Bar high price |
| `low` | `series<float<px>>` | price | Bar low price |
| `close` | `series<float<px>>` | price | Bar close price. On an unclosed bar: the latest price |
| `volume` | `series<float>` | unitless number (see below) | Bar volume |
| `time` | `series<time>` | Unix ms UTC | **Open** time of the bar |
| `time_close` | `series<time>` | Unix ms UTC | **Close** time of the bar, exclusive (equal to `time` of the next bar). On an unclosed bar: the expected close time per the timeframe calendar |
| `bar_index` | `series<int>` | sequence number | 0 at the first loaded bar; increases by 1 per bar |
| `hl2` | `series<float<px>>` | price | `(high + low) / 2` |
| `hlc3` | `series<float<px>>` | price | `(high + low + close) / 3` |
| `ohlc4` | `series<float<px>>` | price | `(open + high + low + close) / 4` |
| `hlcc4` | `series<float<px>>` | price | `(high + low + close + close) / 4` |
| `last_bar_index` | `int` | sequence number | Index of the latest known bar (see 1.3) |

Rules:

1. **Price basis.** Bars are built from the **bid** price for forex/CFD symbols, and from the **last traded** price for symbols on centralized exchanges (crypto, equities, indices). `symbol_info(symbol).price_basis` returns `bid` or `last`. Buy orders fill at the ask, so backtests and live runs add the spread (§2.3).
2. **Rounding.** `hl2`, `hlc3`, `ohlc4`, `hlcc4` are computed as `float` and are not rounded to the price step. They convert to `price` only when they enter an order (spec §4.4).
3. **`volume`.** A unitless number, with no `qty` label, so it is not confused with `position.size`. Forex/CFD symbols usually only have tick volume (the number of price changes); symbols on centralized exchanges have real volume. `symbol_info(symbol).volume_kind` returns `tick` or `real`. Functions that use volume (`ta.vwap`, `ta.mfi`) must handle `volume_kind`.
4. **`time_close`.** For timeframes `MN1` and `W1`, the bar closes on the calendar (end of month, end of week), not after a fixed number of milliseconds. A bar split by a session break (exchange pause) still has a `time_close` per the timeframe, not per the exchange closing time.
5. **`bar_index` is not absolute.** The number of loaded bars depends on the resource level's history limit (5,000 / 10,000 / 50,000 bars, spec §13), so the same bar can carry a different `bar_index` in two runs. Do not condition orders on an absolute `bar_index`. Use differences (`bar_index - entry_bar`) or `position.bars_since_entry`. The compiler warns `GLT-W0801` when `bar_index` stands alone in the condition of a `trade.*` call.
6. History indexing: `close[1]` is the previous bar; beyond the depth, or before enough bars exist, the value is `na` (spec §4.3).

[reference: Pine v6 `open high low close volume time time_close bar_index hl2 hlc3 ohlc4 hlcc4 last_bar_index` · MQL5 `iOpen iHigh iLow iClose iTickVolume iVolume iTime`, `Bars()`]

```glot
let body  = close - open               // dist
let mid   = hl2                        // px
let age   = bar_index - entry_bar      // int, allowed
```

### 1.2 Bar state `bar_state`

| Field | Type | Meaning |
| --- | --- | --- |
| `bar_state.is_first` | `bool` | The first loaded bar (`bar_index == 0`) |
| `bar_state.is_last` | `bool` | The latest bar of the data source (see 1.3) |
| `bar_state.is_confirmed` | `bool` | The bar has closed. Mid-bar tick: `false`. Historical replay: always `true` |
| `bar_state.is_realtime` | `bool` | The bar arrived after the program started (paper trading, live, or the real-time part of an indicator) |
| `bar_state.is_history` | `bool` | The bar was available at start-up. Always equal to `not is_realtime` |
| `bar_state.is_new` | `bool` | First run of this bar (first tick of a new bar, or the only run when `calc_on = close`) |

Values by situation:

| Situation | `is_confirmed` | `is_new` | `is_realtime` | `is_history` |
| --- | --- | --- | --- | --- |
| Backtest, `calc_on = close` | `true` | `true` | `false` | `true` |
| Backtest, `calc_on = tick`, first tick of the bar | `false` | `true` | `false` | `true` |
| Backtest, `calc_on = tick`, last tick of the bar (then the bar closes) | `true` when the bar closes | `false` | `false` | `true` |
| Paper or live, `calc_on = close` | `true` | `true` | `true` | `false` |
| Paper or live, `calc_on = tick`, mid-bar tick | `false` | `true` on the first tick | `true` | `false` |

Note: in a `strategy` with `calc_on = close`, the program body runs only when the bar closes, so `is_confirmed` is always `true`; checking it is meaningful only for `indicator`, `calc_on = tick` and `on_tick`.

[reference: Pine v6 `barstate.isfirst islast isconfirmed isrealtime ishistory isnew` · MQL5 `prev_calculated == 0`, `rates_total`, `OnTick` with changing `iTime`]

### 1.3 `is_last` and `last_bar_index` must not look ahead

In a backtest, "the last bar of the data" is information about the future. To prevent look-ahead:

- **`indicator`:** `is_last` is the latest bar of the source; `last_bar_index` is its index. Use it to draw a label on the last bar, as in Pine.
- **`strategy`, `expert`:** `bar_state.is_last` is always `false` and `last_bar_index` equals `bar_index` during backtests and historical replay. In paper and live runs `is_last` is `true` only when the bar is the **latest real-time** bar. To clean up positions at the end of data, use `on_deinit(reason)` with `reason == "end_of_data"` (§9), not `is_last` (decision 1.37).

This keeps the same code producing the same numbers in backtest and live, and the repaint detector (spec §18) does not flag errors caused by `is_last`.

---
