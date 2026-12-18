# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing: 11. `draw`: drawing on the chart

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 11. `draw`: drawing on the chart

Includes: `plot`, `plotshape`, `plotchar`, `plotcandle`, `plotbar`, `hline`, `fill`, `bgcolor`, `barcolor`, and the groups `label.*`, `line.*`, `box.*`, `polyline.*`, `table.*`. Use **bare names** (`plot(...)`, `label.new(...)`); the prefix `draw.` (`draw.plot`) is also valid and means the same.

### 11.1 General rules

1. **For viewing only.** Drawing never affects trading results; drawn values cannot be read back (there is no "read plot" function).
2. **Call at the top level, on every bar:** `plot`, `plotshape`, `plotchar`, `plotcandle`, `plotbar`, `hline`, `fill`, `bgcolor`, `barcolor`. Inside `if`, `match`, loops: error `GLT-E0611`. A value of `na` means "do not draw on this bar". For conditional drawing: `plot(cond ? x : na)`. Call sites must be static (decision 1.75): each call site is one series with a fixed title and style, counted against the drawing limits at compile time, so a loop such as `for k, v in m { plot(v, k) }` is `GLT-E0611`; write one `plot` per series, or draw the values with a `label` or `table` (rule 3).
3. **Objects** (`label`, `line`, `box`, `polyline`, `table`) are created conditionally, and may be inside branches.
4. **`expert`** has no body that runs every bar: the functions `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` can be called only inside `on_bar(tf)` where `tf` equals the chart timeframe (one point drawn per closed bar); elsewhere `GLT-E0612`. The `label/line/box/table` objects can be called in every `on_*` (decision 1.47).
5. **Colors:** `#RRGGBB`, `#RRGGBBAA` (AA = opacity), `color.up` (blue), `color.down` (orange), `color.accent`, `color.neutral`, `color.rgb(r, g, b, a)`. The default for "rising/buy" is **blue** and for "falling/sell" is **orange** (TradeGlot convention); there is no green/red default.
6. Each call **draws on the chart's timeframe** by the bar's `time`; the program does not draw when on another timeframe (with `data.series`, drawing is by the program's bar).
7. An indicator with `overlay = true` (spec §3) draws on the price chart; `false` draws in a separate pane below.

### 11.2 `plot`

```
fn plot(
    series:    series<float>,
    title:     string = "",
    color:     color | series<color> = color.accent,
    style:     PlotStyle = line,         // line | step | histogram | area | columns | circles | cross
    linewidth: int = 1,                  // 1..8 (pixels); for histogram/columns: relative column width 1..8
    offset:    int = 0,                  // number of bars shifted; see 11.8
    display:   DisplayMask = all,        // all | chart | status_line | none | data_window
    histbase:  float = 0.0,              // base line of histogram/area/columns
    join:      bool = true,              // line/step: connect across `na` bars? false = broken line
    show_last: int? = na,                // draw only the last N bars
    format:    PlotFormat = inherit      // inherit | price | percent | volume | number
) -> PlotHandle
   [reference: Pine v6 plot(series, title, color, linewidth, style, trackprice, histbase, offset, join, editable, show_last, display, format, precision, force_overlay) · MQL5 SetIndexBuffer + PLOT_DRAW_TYPE, #property indicator_*]
```

| `style` | Display | Notes |
| --- | --- | --- |
| `line` | Line connecting the points | Default |
| `step` | Staircase line, connecting horizontally then vertically | For price levels that hold |
| `histogram` | Columns from `histbase` to the value | MACD histogram |
| `area` | Filled area between the line and `histbase` | |
| `columns` | Solid columns from `histbase`, as wide as a bar | |
| `circles` | Round dot at each value | Dot size per `linewidth` |
| `cross` | Plus sign at each value | |

- Value `na`: not drawn (or a break if `join = false`).
- `color` accepts a color series to change per bar: `color = close > open ? color.up : color.down`.
- The return type `PlotHandle` is used for `fill`.
- At most **64** `plot*` calls per program (shared across `plot`, `plotshape`, `plotchar`, `plotcandle`, `plotbar`); exceeding: `GLT-E0613` (decision 3.13).
- Values are written to the data window (`display.data_window`); users turn off individual plots in settings.

### 11.3 `plotshape`, `plotchar`, `plotcandle`, `plotbar`

```
fn plotshape(cond: series<bool>, title: string = "", shape: Shape = circle, at: ShapeAt = above_bar,
             color: color | series<color> = color.accent, size: ShapeSize = small,
             text: string = "", textcolor: color = color.neutral, offset: int = 0,
             display: DisplayMask = all) -> void
   [reference: Pine v6 plotshape(series, title, style, location, color, offset, text, textcolor, size, display)]

fn plotchar(cond: series<bool>, title: string = "", char: string = "*", at: ShapeAt = above_bar,
            color: color | series<color> = color.accent, size: ShapeSize = small,
            text: string = "", textcolor: color = color.neutral, offset: int = 0) -> void
   [reference: Pine v6 plotchar(series, title, char, location, color, offset, text, textcolor, size)]

fn plotcandle(open: series<float<px>>, high: series<float<px>>, low: series<float<px>>, close: series<float<px>>,
              title: string = "", color: color | series<color> = color.up, wickcolor: color | series<color> = na,
              bordercolor: color | series<color> = na, display: DisplayMask = all) -> void
   [reference: Pine v6 plotcandle(open, high, low, close, title, color, wickcolor, bordercolor)]

fn plotbar(open: series<float<px>>, high: series<float<px>>, low: series<float<px>>, close: series<float<px>>,
           title: string = "", color: color | series<color> = color.up, display: DisplayMask = all) -> void
   [reference: Pine v6 plotbar(open, high, low, close, title, color)]
```

- `Shape`: `triangle_up`, `triangle_down`, `circle`, `square`, `diamond`, `cross`, `xcross`, `arrow_up`, `arrow_down`, `flag`, `label_up`, `label_down`.
- `ShapeAt`: `above_bar` (above the bar), `below_bar` (below the bar), `top` (top of the chart pane), `bottom` (bottom of the pane), `absolute(price)` (at a price level). Note: `absolute` uses the price of the current bar itself.
- `ShapeSize`: `tiny`, `small`, `normal`, `large`, `huge`.
- `plotchar` takes **one Unicode character** (multiple characters are cut to the first). Using emoji in a chart is up to the user; the sample documentation does not use them.
- `plotcandle`, `plotbar`: draw **additional** candles/bars (for example Heikin-Ashi candles overlaid). `high`, `low` must satisfy `high >= max(open, close)`, `low <= min(open, close)`; otherwise it draws but warns `GLT-W0611`.
- In a `strategy`, meaning is preserved: `plotshape(buy_signal, shape = arrow_up, at = below_bar, color = color.up)`.

### 11.4 `hline`

```
fn hline(price: float<px>, title: string = "", color: color = color.neutral, linestyle: LineStyle = dashed,
         linewidth: int = 1, display: DisplayMask = all) -> HLineHandle
   [reference: Pine v6 hline(price, title, color, linestyle, linewidth, editable)]
```

- `price` is a **constant** or `input` (does not change per bar). For a level that changes per bar: use `plot(level, style = step)`.
- `LineStyle`: `solid`, `dashed`, `dotted`.

### 11.5 `fill`

```
fn fill(a: PlotHandle | HLineHandle, b: PlotHandle | HLineHandle,
        color: color | series<color> = #3D8BFF30,
        title: string = "") -> void

fn fill(a: PlotHandle | HLineHandle, b: PlotHandle | HLineHandle,
        top_value: float, bottom_value: float,
        top_color: color, bottom_color: color,
        title: string = "") -> void              // gradient by value
   [reference: Pine v6 fill(plot1, plot2, color, title, display), fill(hline1, hline2, ...), gradient: fill(plot1, plot2, top_value, bottom_value, top_color, bottom_color)]
```

- Between 2 `plot`s: fills the area between the two lines. Between 2 `hline`s: fills the area between two levels (for example the RSI overbought zone 70–100). One `plot` and one `hline` also works.
- Gradient: the color changes from `bottom_color` (at `bottom_value`) to `top_color` (at `top_value`) by the **value of the upper plot** at each bar; outside the range it keeps the end colors. The type of `top_value`/`bottom_value` is a value in the same unit as the first plot.
- The two parameters `a`, `b` are **handles**, so the `plot` must be assigned to a variable first.

```glot
let p1 = plot(ema20, "EMA 20", color = color.accent)
let p2 = plot(ema50, "EMA 50", color = color.neutral)
fill(p1, p2, color = ema20 > ema50 ? #3D8BFF30 : #FF8A3D30)
```

### 11.6 `bgcolor`, `barcolor`

```
fn bgcolor(color: series<color>, offset: int = 0, title: string = "", display: DisplayMask = all) -> void
fn barcolor(color: series<color>, offset: int = 0, title: string = "", display: DisplayMask = all) -> void
   [reference: Pine v6 bgcolor, barcolor]
```

- `bgcolor` fills the background of the bar column; `barcolor` changes the bar color. Value `na`: no change.
- At most 8 calls of each kind.
- Same `offset` rules as 11.8.

### 11.7 `label`, `line`, `box`, `polyline`, `table`

**Labels:**

```
fn label.new(x: int | time, y: float<px>, text: string = "", xloc: XLoc = bar_index,
             style: LabelStyle = label_down, color: color = color.accent, textcolor: color = color.neutral,
             size: ShapeSize = normal, tooltip: string = "") -> Label
fn label.set_xy(l: Label, x: int | time, y: float<px>) -> void
fn label.set_text(l: Label, text: string) -> void
fn label.set_color(l: Label, color: color) -> void
fn label.set_textcolor(l: Label, color: color) -> void
fn label.set_style(l: Label, style: LabelStyle) -> void
fn label.set_tooltip(l: Label, tip: string) -> void
fn label.delete(l: Label) -> void
fn label.get_x(l: Label) -> int | time
fn label.get_y(l: Label) -> float<px>
   [reference: Pine v6 label.new/set_*/delete/get_*]
```

- `xloc`: `bar_index` (x is a bar index) or `bar_time` (x is a `time`).
- `LabelStyle`: `label_up`, `label_down`, `label_left`, `label_right`, `label_center`, `circle`, `square`, `diamond`, `arrow_up`, `arrow_down`, `none` (text only).
- `text` at most 500 characters.

**Lines, boxes, polylines:**

```
fn line.new(x1: int | time, y1: float<px>, x2: int | time, y2: float<px>, xloc: XLoc = bar_index,
            extend: Extend = none, color: color = color.neutral, style: LineStyle = solid, width: int = 1) -> Line
fn line.set_xy1 / set_xy2 / set_color / set_style / set_width / set_extend / delete / get_price(l, x)

fn box.new(left: int | time, top: float<px>, right: int | time, bottom: float<px>, xloc: XLoc = bar_index,
           border_color: color = color.neutral, border_width: int = 1, border_style: LineStyle = solid,
           bgcolor: color = #3D8BFF20, text: string = "", extend: Extend = none) -> Box
fn box.set_lefttop / set_rightbottom / set_border_color / set_bgcolor / set_text / delete

fn polyline.new(points: array<ChartPoint>, closed: bool = false, xloc: XLoc = bar_index,
                line_color: color = color.neutral, fill_color: color = na, line_style: LineStyle = solid,
                line_width: int = 1) -> Polyline
fn draw.point(x: int | time, y: float<px>) -> ChartPoint        // named `draw.point` (not `chart.point`) to avoid clashing with the `chart` value of §2.1
fn polyline.delete(p: Polyline) -> void
   [reference: Pine v6 line.new, box.new, polyline.new, chart.point (Glot: draw.point)]
```

- `Extend`: `none`, `left`, `right`, `both`.
- `polyline.points`: at most 10,000 points (Pine's limit is 10,000; Glot uses the same value). At most 50 polylines alive at once (see the limits table).
- `get_price(l, x)`: the line's price at `x`, by slope (used for trend channels). Outside the segment when not `extend`ed: `na`.

**Fills between two lines (decision 1.55):**

```
fn linefill.new(l1: Line, l2: Line, color: color) -> LineFill
fn linefill.set_color(f: LineFill, color: color) -> void
fn linefill.get_line1(f: LineFill) -> Line
fn linefill.get_line2(f: LineFill) -> Line
fn linefill.delete(f: LineFill) -> void
   [reference: Pine v6 linefill.new, set_color, get_line1, get_line2, delete]
```

- The fill covers the area between the two lines and follows them when they move or extend. Deleting either line deletes the fill.
- At most one fill per pair of lines: a second `linefill.new` with the same two lines (in either order) returns the existing fill with the new color.

**Every live object of a kind (decision 1.55):**

```
fn label.all() -> array<Label>
fn line.all() -> array<Line>
fn box.all() -> array<Box>
fn polyline.all() -> array<Polyline>
fn linefill.all() -> array<LineFill>
fn table.all() -> array<Table>
   [reference: Pine v6 label.all, line.all, box.all, polyline.all, linefill.all, table.all]
```

Objects this program created that are still alive, oldest first. The array is a copy: deleting an object does not change an array read earlier.

**Tables:**

```
fn table.new(position: TablePos, columns: int, rows: int, bgcolor: color = na, border_color: color = na,
             border_width: int = 0, frame_color: color = na, frame_width: int = 0) -> Table
fn table.cell(t: Table, column: int, row: int, text: string = "", width: float = 0, height: float = 0,
              text_color: color = color.neutral, text_halign: HAlign = center, text_size: ShapeSize = normal,
              bgcolor: color = na, tooltip: string = "") -> void
fn table.merge_cells(t: Table, c1: int, r1: int, c2: int, r2: int) -> void
fn table.clear(t: Table, c1: int = 0, r1: int = 0, c2: int = -1, r2: int = -1) -> void
fn table.delete(t: Table) -> void
   [reference: Pine v6 table.new, table.cell, table.merge_cells, table.clear, table.delete]
```

- `TablePos`: `top_left`, `top_center`, `top_right`, `middle_left`, `middle_center`, `middle_right`, `bottom_left`, `bottom_center`, `bottom_right`. **One table** per position; creating a second table at an occupied position replaces the old one.
- Cell indexes start at 0. A cell out of range: `GLT-E0213`. At most 20 columns and 50 rows: a larger `table.new` is `GLT-E0217` (decision 3.13).
- A table is pinned to the chart frame and does not drift with bars.
- Colors: `bgcolor = na` means transparent.
- Information displayed in a table (for example `trades.stats` statistics) is for viewing only; it contains **no** sensitive data (the account number is not available, §6.2).

**Object count limits**

| Object | Maximum alive at once | When exceeded |
| --- | --- | --- |
| `label` | 500 | Oldest deleted (spec §9.2) |
| `line` | 500 | Oldest deleted |
| `box` | 500 | Oldest deleted |
| `polyline` | 100 (each at most 10,000 points) (decision 3.13) | Oldest deleted |
| `linefill` | 500 | Oldest deleted |
| `table` | 9 (one per position); at most 20 columns × 50 rows, 1,000 cells (decision 3.13) | Cell out of range: `GLT-E0213`; `table.new` with more columns or rows: `GLT-E0217` |
| `plot*` (combined) | 64 | `GLT-E0613` |
| `hline` | 32 | `GLT-E0613` |
| `fill` | 32 | `GLT-E0613` |
| `bgcolor`, `barcolor` | 8 each | `GLT-E0613` |
| Total drawing objects per kind, every resource level | 500 | Per the limits table in spec §13 |

The limits are the same at every resource level (spec §13: 500).

### 11.8 Rules against misleading backdrawing

Backdrawing means drawing something on a bar **older** than the current bar using information known only **after** that bar. Looking at the historical chart, the signal appears to have been known beforehand, when at the time it was not. This is the main source of strategies that "look great on the chart and lose when run live".

1. **Negative `offset`** (shifting a plot into the past, for example the Ichimoku cloud `offset = -26`):
   - `indicator`: allowed, but the chart shows a "back-drawn" label and the data pane marks the value as "known later". Library code (`ta.ichimoku`) declares this itself.
   - `strategy`, `expert`: `offset < 0` is **forbidden**: `GLT-E0614` (decision 1.47: negative `offset` is forbidden in `strategy` and `expert`).
   - `offset > 0` (shifting into the future, drawing late) is always valid.
2. **`label.new`, `line.new`, `box.new` at an `x` earlier than the current bar** (for example labeling a pivot high at a bar 5 bars back, because the pivot needs 5 later bars to confirm): allowed, but the object is **automatically tagged "late"**, shows a small icon in the tooltip ("confirmed N bars later"), and is counted in the repaint report. A chart in replay view **shows the object at the bar where it was created**, not at bar `x`, so viewers are not misled (decision 1.47).
3. **`plotshape`/`plotchar` with `offset < 0`** follow rule 1; to mark a pivot, use `offset = 0` at the confirmation bar or `label.new` per rule 2.
4. **`bgcolor`/`barcolor` with `offset < 0`** follow rule 1.
5. **Editing old objects** (`label.set_xy`, `box.set_right`...) is valid; changes onto old bars are also tagged "late" when the creation uses new information.
6. **`data.series` data with `lookahead = on`** (`indicator` only): every `plot` that uses that value is tagged "look-ahead" (§2.6).
7. **The repaint detector** (spec §18) reports every place where the historical picture differs from the real-time picture because of rules 1 and 2.
8. Errors/warnings: `GLT-E0614` (forbidden), `GLT-W0612` (warning for too many late objects: more than 50 per 1,000 bars). The count is over the whole run: the warning fires when late objects exceed `50 × max(bars, 1,000) / 1,000`, so a run shorter than 1,000 bars is measured against 1,000 and warns above 50 late objects (decision 1.95).

---
