# Five conversion examples to Glot 0.3 (draft)

Each example has the original code, the Glot code after the converter has run and been cleaned up to the native API, and an excerpt of the conversion report. The original code is sample code written for this document. The conversion results are illustrations; there is no real converter yet.

---

## 1. Pine v5: two-EMA indicator

**Pine v5**
```pine
//@version=5
indicator("EMA cross", overlay = true)
fastLen = input.int(9, "Fast")
slowLen = input.int(21, "Slow")
f = ta.ema(close, fastLen)
s = ta.ema(close, slowLen)
plot(f, color = color.blue)
plot(s, color = color.orange)
plotshape(ta.crossover(f, s), style = shape.triangleup, location = location.belowbar, color = color.blue)
```

**Glot**
```glot
glot 0.3

indicator "EMA cross" (overlay = true)

input fastLen = 9  (title = "Fast", min = 1)
input slowLen = 21 (title = "Slow", min = 1)

let f = ta.ema(close, fastLen)
let s = ta.ema(close, slowLen)

plot(f, "Fast EMA", color = color.up)
plot(s, "Slow EMA", color = color.down)
plotshape(f crosses_over s, shape = triangle_up, at = below_bar, color = color.up)
```

**Report:** 9/9 lines converted automatically · no `compat` used · compared on 5,000 XAUUSD M15 bars: exact match.

---

## 2. Pine v5: strategy with a higher-timeframe filter (`request.security`)

**Pine v5**
```pine
//@version=5
strategy("Pullback H4", overlay = true, default_qty_type = strategy.percent_of_equity, default_qty_value = 10)
ema20 = ta.ema(close, 20)
h4ema = request.security(syminfo.tickerid, "240", ta.ema(close, 50), lookahead = barmerge.lookahead_on)
longCond = ta.crossover(close, ema20) and close > h4ema
if longCond
    strategy.entry("L", strategy.long)
    strategy.exit("X", "L", loss = 300, profit = 600)
```

**Glot**
```glot
glot 0.3

strategy "Pullback H4" (overlay = true, fill = pine)

let ema20 = ta.ema(close, 20)
let h4    = data.series(symbol, H4, lookahead = off)
let h4ema = ta.ema(h4.close, 50)

if close crosses_over ema20 and close > h4ema {
    trade.buy(
        size = equity_pct(10%),
        sl   = dist.points(300),
        tp   = dist.points(600),
        id   = "L",
        reason = "pullback_h4"
    )
}

test "no entries when price is below the H4 EMA50" {
    let r = run(fixture.trend_down(500, seed = 3))
    expect(r.trades.count == 0)
}
```

**Report:**
- 8/8 lines converted. `strategy.exit(loss, profit)` is measured in ticks (`syminfo.mintick`), converted to `dist.points(300)` and `dist.points(600)` on the symbol's price step.
- **Semantics fixed:** the original uses `lookahead_on` without shifting the index by `[1]`, so it looks ahead at the H4 close (a falsely good backtest). Glot forbids this in `strategy` (`GLT-E0101`), so the converter uses `lookahead = off`.
- Comparison with TradingView: **no match, by design**. The report states that the 37 trades in the original exist only because of look-ahead. To keep the original behavior for comparison: run `compat.pine` mode in an `indicator`, not in a `strategy`.

---

## 3. Pine v4: RSI mean reversion (old syntax)

**Pine v4**
```pine
//@version=4
strategy("RSI revert", overlay=false)
len = input(14, minval=1)
r = rsi(close, len)
if crossover(r, 30)
    strategy.entry("L", strategy.long)
if crossunder(r, 70)
    strategy.close("L")
plot(r)
hline(30)
hline(70)
```

**Glot**
```glot
glot 0.3

strategy "RSI revert" (overlay = false, fill = pine)

input len = 14 (min = 1)

let r = ta.rsi(close, len)

if r crosses_over 30 {
    trade.buy(size = equity_pct(100%), id = "L", reason = "rsi_oversold_exit")
}
if r crosses_under 70 {
    trade.close("L", reason = "rsi_overbought_exit")
}

plot(r, "RSI")
hline(30)
hline(70)
```

**Report:**
- v4 syntax upgraded automatically: `rsi` → `ta.rsi`, untyped `input` → `input` with inferred type.
- Pine enters 1 contract by default. Glot has no "1 contract" that is portable across brokers, so the converter picks `equity_pct(100%)` and attaches a warning: "the order has no SL and uses the full equity; add `sl` and switch to `risk_pct`".
- Entry and exit signals compared: exact match. Size differs because of a different convention, stated in the report.

---

## 4. MQL5: EMA-cross EA using `CTrade`

**MQL5**
```cpp
#include <Trade\Trade.mqh>
input int    FastPeriod = 10;
input int    SlowPeriod = 30;
input double RiskLots   = 0.10;
input int    SL_Points  = 300;
CTrade trade;
int hFast, hSlow;

int OnInit() {
   hFast = iMA(_Symbol, PERIOD_M15, FastPeriod, 0, MODE_EMA, PRICE_CLOSE);
   hSlow = iMA(_Symbol, PERIOD_M15, SlowPeriod, 0, MODE_EMA, PRICE_CLOSE);
   return INIT_SUCCEEDED;
}

void OnTick() {
   static datetime last = 0;
   datetime t = iTime(_Symbol, PERIOD_M15, 0);
   if (t == last) return;
   last = t;
   double f[], s[];
   ArraySetAsSeries(f, true); ArraySetAsSeries(s, true);
   CopyBuffer(hFast, 0, 1, 2, f);
   CopyBuffer(hSlow, 0, 1, 2, s);
   if (f[1] <= s[1] && f[0] > s[0] && !PositionSelect(_Symbol)) {
      double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      trade.Buy(RiskLots, _Symbol, ask, ask - SL_Points * _Point, 0);
   }
}
```

**Glot**
```glot
glot 0.3

expert "EMA cross M15" (account = netting)

input fastPeriod = 10
input slowPeriod = 30
input riskPct    = 1%   (title = "Risk per trade", min = 0.1%, max = 5%)
input slPoints   = 300

on_bar(M15) {
    let fast = ta.ema(close, fastPeriod)    // computed on every closed M15 bar, outside the branch (GLT-E0201)
    let slow = ta.ema(close, slowPeriod)
    if fast crosses_over slow and position.size == 0 {
        trade.buy(
            size = risk_pct(riskPct),
            sl   = dist.points(slPoints),
            reason = "ema_cross_long"
        )
    }
}
```

**Report:**
- 22 original lines became 14 lines.
- The "run only on a new bar" pattern (`static datetime last` + `iTime`) is recognized and converted to `on_bar(M15)`.
- `iMA` + `CopyBuffer` + `ArraySetAsSeries` become `ta.ema` on a series (add `style = mt5` when MT5's warm-up numbers must match). The `[1]`/`[0]` indexes of the reversed array are translated correctly to closed bars.
- **Size change:** `RiskLots = 0.10` is a fixed lot size (warning `GLT-W0301`). The converter can keep a faithful version with `lots(0.10)`, but proposes `risk_pct(1.0)` so the bot is portable across brokers. The user chooses in the comparison tool.
- Compared with the Strategy Tester (every-tick mode, 2025): the trade list matches the `lots(0.10)` version exactly.
- **Portability score** (spec §19, decision 1.78): the `risk_pct(1%)` version scores 85/100: size 30, SL by `dist.points` 20, symbols 15, no server time 10, no `compat` 10; it loses the 15 slippage points because it has neither a `risk` block nor `max_slippage`. The `lots(0.10)` version also loses the 30 size points and scores 55/100 (cannot export TGS-13).

---

## 5. MQL4: Asian-session breakout EA using `OrderSend`

**MQL4**
```cpp
extern double Lots = 0.05;
extern int StartHour = 0, EndHour = 7, Buffer = 20;
double hi, lo; int lastDay = -1;

int start() {
   if (TimeDay(TimeCurrent()) != lastDay && Hour() == EndHour) {
      int n = EndHour - StartHour;
      hi = High[iHighest(NULL, PERIOD_H1, MODE_HIGH, n, 1)];
      lo = Low[iLowest(NULL, PERIOD_H1, MODE_LOW, n, 1)];
      lastDay = TimeDay(TimeCurrent());
   }
   if (OrdersTotal() == 0 && lastDay == TimeDay(TimeCurrent())) {
      if (Ask > hi + Buffer * Point)
         OrderSend(Symbol(), OP_BUY, Lots, Ask, 3, lo, Ask + (hi - lo) * 2, "asia", 0);
      if (Bid < lo - Buffer * Point)
         OrderSend(Symbol(), OP_SELL, Lots, Bid, 3, hi, Bid - (hi - lo) * 2, "asia", 0);
   }
   return 0;
}
```

**Glot**
```glot
glot 0.3

expert "Asian Session Breakout" (account = netting)

input startHour = 0
input endHour   = 7
input buffer    = 20    (title = "Buffer (points)")
input riskPct   = 0.5%

var hi: float<px>? = na
var lo: float<px>? = na
var day = -1

risk {
    max_open_positions = 1
}

on_bar(H1) {
    let n  = endHour - startHour
    let hh = ta.highest(high, n)[1]          // stateful function: computed on every bar, outside the branch (GLT-E0201)
    let ll = ta.lowest(low, n)[1]
    if time.hour(time) == endHour and time.day(time) != day {
        hi  = hh
        lo  = ll
        day = time.day(time)
    }
}

on_tick(t) {
    if day != time.day(t.time) or position.size != 0 or hi is na { return }
    let range = hi - lo                                  // px - px = dist
    if t.ask > hi + dist.points(buffer) {                // px + dist = px
        trade.buy(size = risk_pct(riskPct), sl = level(lo), tp = range * 2,
                  max_slippage = dist.points(3), reason = "asia_break_long")
    } else if t.bid < lo - dist.points(buffer) {
        trade.sell(size = risk_pct(riskPct), sl = level(hi), tp = range * 2,
                   max_slippage = dist.points(3), reason = "asia_break_short")
    }
}
```

**Report:**
- MQL4 `start()` is split into two events: the range is computed in `on_bar(H1)`, orders are placed in `on_tick`.
- **Hidden bug in the original fixed:** `High[iHighest(NULL, PERIOD_H1, …)]` takes an index from the H1 timeframe but reads the `High` array of the chart timeframe it is attached to. If the EA is attached to an M15 chart it reads the wrong bars. Glot uses `ta.highest(high, n)` directly inside `on_bar(H1)`, so it always uses the right timeframe. The report flags "differs from the original when run on a timeframe other than H1".
- `OrdersTotal() == 0` becomes `position.size != 0` plus the block `risk { max_open_positions = 1 }`. This limit is enforced by the risk gate, not just by the code.
- Slippage of `3` points becomes `max_slippage`. `Lots = 0.05` is proposed as `risk_pct(0.5%)` (warning `GLT-W0301` if lots are kept).
- **Units:** `hi - lo` is inferred as a distance (`dist`), so it is used directly for `tp`. MQL4's `Buffer * Point` becomes `dist.points(buffer)`. `sl = level(lo)` is converted to `price` and rounded to the right price step, so there is no "invalid stops" error when the broker has a different price step.
- **Portability score** (spec §19, decision 1.78): 90/100. The 10 server-time points are lost because the Asian session hours are read with `time.hour(time)` and `time.day(time)` without a `tz`, that is in server time; declaring `session("0000-0700", tz = "UTC")` or passing `tz` to the `time.*` calls is proposed. The other criteria pass: `risk_pct`, `level(lo)` and `range * 2` computed from data, no raw symbol, a `risk` block with `max_slippage` on every order, no `compat`.
- Compared with the Strategy Tester on H1: exact match.

---

## Lessons for the converter

1. The converter does not just translate line by line. It recognizes **familiar patterns** (new bar, reversed array, entering one contract) and converts them to native Glot structures.
2. When the original code has a **semantic bug** (look-ahead, reading the wrong timeframe), Glot fixes it and says so clearly. It neither silently keeps the bug nor silently fixes it.
3. **Position size** is where platforms differ the most. Always let the user choose between "faithful to the original" (`lots`) and "portable" (`risk_pct`).
4. Unit types catch errors at conversion time: if the original code wrongly adds a price to an oscillator value, the report records `GLT-E0801` with the original line.
5. Each example here will become a conversion test case; the generated `test` block gives the developer ready-made tests when listing on the marketplace.
