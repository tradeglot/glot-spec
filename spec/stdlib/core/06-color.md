# Glot 0.2 Core Library: Types, Operators and Utilities: 6. `color`

Part of [core.md](../core.md) (index, conventions and contents).

## 6. `color`

`color` has 4 channels of 8 bits: red, green, blue, opacity (alpha), stored as `#RRGGBBAA`. If alpha is not written it is `FF` (fully opaque). `a = 0` is transparent.

### 6.1 Constants

**Brand** (used for every chart, instead of red/green; buy/up is blue, sell/down is orange):

| Constant | Value | Used for |
| --- | --- | --- |
| `color.up` | `#3D8BFF` | buy, up |
| `color.down` | `#FF7A3D` | sell, down |
| `color.accent` | `#6D5BFF` | accent, main line |
| `color.real` | `#E8B931` | real money (gold label) |
| `color.paper` | `#2BB5A0` | paper trading (teal) |

**Basic** (following the CSS palette): `color.white #FFFFFF`, `color.black #000000`, `color.gray #808080`, `color.silver #C0C0C0`, `color.red #FF0000`, `color.maroon #800000`, `color.orange #FFA500`, `color.yellow #FFFF00`, `color.olive #808000`, `color.lime #00FF00`, `color.green #008000`, `color.teal #008080`, `color.aqua #00FFFF`, `color.blue #0000FF`, `color.navy #000080`, `color.fuchsia #FF00FF`, `color.purple #800080`, `color.transparent #00000000`.

**Viewer theme** (decision 1.59): drawn in the colors of the theme the viewer has chosen.

| Constant | Dark theme | Light theme | Used for |
| --- | --- | --- | --- |
| `color.text` | `#D1D4DC` | `#131722` | text and lines that must read on the chart background |
| `color.background` | `#131722` | `#FFFFFF` | shapes that hide what is behind them |

- A program's results never depend on the theme: `color.r/g/b/a`, `color.mix`, `color.gradient`, `color.to_hex` and comparisons read a theme color as its dark-theme value, and `color.with_alpha` turns it into that value with the new opacity.
- Only a theme color passed as it is (a variable that holds it, or the constant itself) to a drawing argument (`plot(color = ...)`, `label.new(textcolor = ...)`, `box.new(bgcolor = ...)`, ...) follows the viewer's theme. An image export or a run with no viewer uses the dark theme.

The basic red/green colors exist for compatibility with converted code; new code should use `color.up` and `color.down`.

### 6.2 Building and adjusting colors

```
fn color.rgb(r: int, g: int, b: int) -> color
   [na: channel outside [0, 255] → GLT-E0211] [reference: Pine v6 color.rgb · MQL5 (r | g << 8 | b << 16)]
fn color.rgba(r: int, g: int, b: int, a: float) -> color
   [na: channel outside [0, 255] or a outside [0, 1] → GLT-E0211] [reference: Pine v6 color.rgb(r,g,b,transp) · MQL5 ColorToARGB]
fn color.with_alpha(c: color, a: float) -> color
   [na: a outside [0, 1] → GLT-E0211] [reference: Pine v6 color.new(c, transp) · MQL5 ColorToARGB(c, alpha)]
fn color.mix(c1: color, c2: color, t: float) -> color
   [na: t outside [0, 1] is clamped to [0, 1]; t na → na] [reference: Pine v6 color.from_gradient (2 colors) · MQL5 (none)]
fn color.gradient(value: T, lo: T, hi: T, c1: color, c2: color) -> color?  where T: int | float<U> | price | money | time
   [na: value na → na; lo = hi → GLT-E0211] [reference: Pine v6 color.from_gradient · MQL5 (none)]
fn color.r(c: color) -> int
fn color.g(c: color) -> int
fn color.b(c: color) -> int
fn color.a(c: color) -> float
   [reference: Pine v6 color.r/g/b/t · MQL5 (c & 0xFF), ((c >> 8) & 0xFF)...]
fn color.to_hex(c: color) -> string
fn color.from_hex(s: string) -> color?
   [na: not "#RRGGBB" or "#RRGGBBAA" → na]
```

- **Opacity** is a `float` in `[0, 1]` (1 is opaque), the opposite of Pine's transparency convention `0 ... 100`; `compat.pine` converts automatically (`transp` becomes `1 - transp/100`). Stored as `round(a * 255)` (nearest, exact halves away from 0).
- `color.a` returns `alpha / 255.0`.
- `mix(c1, c2, t)`: each channel is `round(c1 + (c2 - c1) * t)` in sRGB space, computed in `float` in exactly this order of operations, with no gamma. `t = 0` gives `c1`, `t = 1` gives `c2`. The alpha channel is mixed too.
- `gradient(value, lo, hi, c1, c2)`: `t = clamp((value - lo) / (hi - lo), 0, 1)` (the subtraction keeps the label, then the division gives a unitless number), then `mix(c1, c2, t)`. `lo > hi` is valid (reversed direction). `time` uses `(value - lo) / (hi - lo)` as `duration / duration`.
- Function count: `color.up`... are constants and are not counted as functions.

```glot
let c = color.gradient(ta.rsi(close, 14), 30, 70, color.down, color.up)
plot(ta.rsi(close, 14), color = c)
bgcolor(color.with_alpha(color.accent, 0.08))
```

---
