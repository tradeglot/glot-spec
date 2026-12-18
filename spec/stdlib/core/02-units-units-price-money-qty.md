# Glot 0.3 Core Library: Types, Operators and Utilities: 2. `units`: units, `price`, `money`, `qty`

Part of [core.md](../core.md) (index, conventions and contents).

## 2. `units`: units, `price`, `money`, `qty`

The names below are available without a prefix (`as_px(x)` and `units.as_px(x)` are the same).

### 2.1 Label rule table

Label abbreviation: `S` is a unitless number (`float` or `int`).

| Operation | `px` | `dist` | `pct` | `money` (`float<money>`) | `qty` (`float<qty>`) |
| --- | --- | --- | --- | --- | --- |
| `+` same label | price sum: valid only divided back by its weight (`(high + low) / 2`), otherwise error | `dist` | `pct` | `money` | `qty` |
| `-` same label | `dist` | `dist` | `pct` | `money` | `qty` |
| `px + dist`, `px - dist` | `px` | | | | |
| `* S`, `S *` | `px` | `dist` | `pct` | `money` | `qty` |
| `/ S` | `px` | `dist` | `pct` | `money` | `qty` |
| `/` same label | `S` | `S` | `S` | `S` | `S` |
| `dist / px` | | `S` | | | |
| `* pct` | `dist` | `dist` | `pct` (multiplying two `pct`: error) | `money` | `qty` |
| `+ literal`, `- literal` | `px` (literal is `dist`) | `dist` | `pct` | `money` | `qty` |
| `+ S`, `- S` (`S` a variable or result) | error | error | error | error | error |
| `* same label` | error | error | error | error | error |
| `== != < > <= >=` same label | allowed | allowed | allowed | allowed | allowed |
| comparison with a literal | allowed | allowed | allowed | allowed | allowed |
| comparison with a different label | `GLT-E0802` | `GLT-E0802` | `GLT-E0802` | `GLT-E0802` | `GLT-E0802` |

`S ± label` and `label × label` (except `* pct`) are `GLT-E0801`. A *literal* (or an unlabeled numeric `input`) is not an `S` here: in `+`, `-` and comparisons it takes the label of the other operand (decisions 1.72, 1.74; the exact rule is in §1.3). A sum of prices is a *price sum* whose only valid use is division by its weight, which gives `px` (decision 1.73, §1.2). For the fixed types: a literal next to `price` is a `dist`, next to `qty` a `qty`; `money ± literal` stays `GLT-E0803`.

### 2.2 Adding and stripping labels

```
fn as_px(x: float) -> float<px>
   [na: na → na]
   [reference: Pine v6 (none, dynamic types) · MQL5 (double)]
fn as_dist(x: float) -> float<dist>
   [na: na → na]
fn as_pct(f: float) -> float<pct>        // f is a ratio: as_pct(0.015) == 1.5%
   [na: na → na]
fn pct(p: float) -> float<pct>           // p is a percent number: pct(1.5) == 1.5%
   [na: na → na]
fn as_qty(x: float) -> float<qty>
   [na: na → na]
x.raw -> float                           // strips the label, keeps the value
   [na: na → na]
```

- `as_*` accepts an unlabeled `float` (or `int`). Passing a value that already has another label is error `GLT-E0801`: strip the label first with `.raw`.
- `x.raw` accepts `float<U>`, `price`, `qty`, `float<pct>`. For `float<pct>` it gives the ratio: `1.5%.raw = 0.015`. For `price` it gives the `float` value of the price (like `float(p)` but without the label). `money` has **no** `.raw`: use `.to_float()` (labeled) and then `.raw`.
- Every use of `as_*` and `.raw` is counted in the "label escape count" in the validation report (spec §4.4).

```glot
let ratio = (high - low) / close          // dist / px = unitless number
let wide  = ratio > pct(0.5)              // error GLT-E0802: compares a unitless number with pct
let wide2 = ratio.raw > pct(0.5).raw      // correct but a label escape; better written: (high - low) > close * 0.5%
```

### 2.3 Displaying and computing with `pct`

- A `float<pct>` variable stores the ratio; it is displayed with `{p:%}` (multiplies by 100, appends `%`): `{1.5%:%}` gives `1.5%`, `{1.5%:.2%}` gives `1.50%`.
- `px * 1.5%` gives `dist` (one percent of the price). `dist * 1.5%` gives `dist`.
- `pct / pct` gives a unitless number; `pct * number` gives `pct`.

### 2.4 Rounding of `price`, `money`, `qty`

**One rounding rule everywhere: half away from zero** (decision 1.24). It applies to `price`, `money`, `round`, `:.2f` formatting, and `account.convert`. `qty` rounds `down` by default.

There are four standard rounding modes, shared by `price(...)`, `qty(...)` and `math.round_to_step` (which takes every mode but `toward_safety`, decision 1.127):

| Mode | Rule |
| --- | --- |
| `nearest` | nearest; exactly halfway goes away from 0 (so `0.5` goes to `1`, `-0.5` goes to `-1`) |
| `up` | toward +∞ (ceiling) |
| `down` | toward −∞ (floor) |
| `toward_safety` | SL only, needs `side`; buy: up (the SL price moves toward the entry price, smaller risk); sell: down |

Every rounding is computed **exactly with rational numbers** (a `float` value is an exact binary number, a price step is an exact decimal number), never by dividing `float` and then rounding, so that exact halves are recognized and two implementations give the same result. `toward_safety` applies to SL: buy rounds up, sell rounds down, so rounding never increases risk; for TP use `nearest` (decision 1.23).

### 2.5 `price`

`price` is a pair (`ticks: int128`, `step`) where `step` is the symbol's price step, an exact decimal number (for example 0.01, 0.25, 0.00001); the value is `ticks × step`.

```
fn price(x: float<px> | float, mode = nearest, side = na, symbol = symbol) -> price
   [na: na → na (price?)]
   [reference: Pine v6 math.round_to_mintick · MQL5 NormalizeDouble(x, _Digits)]
fn round_price(x: float<px>, mode = nearest, side = na, symbol = symbol) -> price   // alias of price(...)
p.to_float() -> float<px>
   [reference: Pine v6 float · MQL5 (double)]
p.ticks -> int
   [na: error GLT-E0218 if outside the 64-bit int range]
p.step -> float<dist>
```

- `price(x)` rounds `x` to a multiple of the price step according to `mode`. `mode = toward_safety` requires `side = buy | sell` (type `Side` of `data-and-trading.md` §4.2); omitting it is compile error `GLT-E0211`.
- `x` is `na` or outside the 128-bit range: `na` or error `GLT-E0211`; `na` gives `na`.
- Indicators run on `float`; the runtime calls `price(x)` with `mode = nearest` automatically when a `float<px>` enters a place that needs `price` (order argument `level(x)`, limit/stop prices, SL/TP). An SL can be written explicitly as `level(price(x, mode = toward_safety, side = buy))`.
- `p.to_float()` converts to `float<px>` by rounding to nearest (exact when `ticks × step` is representable).
- **Arithmetic:** `price ± dist` gives `price` (`dist` is converted to a number of steps with `nearest`); `price - price` gives `dist`; `price` with a `price` of a different symbol is an error. Comparing `price` with `price` compares the integer `ticks`; `price` with `float<px>` is compared exactly with rational numbers, with no rounding (decision 1.22).
- **Display:** the number of decimal places is the number of digits needed to write the price step exactly (step 0.01 shows 2; step 0.25 shows 2; step 0.00001 shows 5), with a comma thousands separator: `4,116.40`. Reformat with `str.format_price` (§4) or `{p:.1f}`.

```glot
let entry = close                            // float<px>, computed by an indicator
let sl    = price(entry - ta.atr(14) * 1.5, mode = toward_safety, side = buy)
trade.buy(size = risk_pct(1%), sl = level(sl), reason = "pb")   // sl is an exact price on the step grid
```

### 2.6 `money` and currencies

`money` is a pair (`minor: int128`, `currency`); the value is `minor / 10^exp`, where `exp` is the number of decimal places of the currency.

```
fn money(x: float | float<money>, currency: string) -> money
   [na: na → na (money?)]
   [reference: Pine v6 (none) · MQL5 AccountInfoString(ACCOUNT_CURRENCY) + NormalizeDouble]
m.to_float() -> float<money>
   [reference: Pine v6 float · MQL5 (double)]
m.currency -> string
m.minor -> int
   [na: error GLT-E0218 if outside the 64-bit int range]
fn money.zero(currency: string) -> money
```

- `money(x, "USD")` rounds `x` to the smallest unit with `nearest` (exact, using rational numbers). `currency` is an uppercase code from the table pinned with the compiler release; an unknown code is `GLT-E0211`.
- The number of decimal places `exp` follows the pinned table, for example: `USD 2`, `EUR 2`, `GBP 2`, `JPY 0`, `VND 0`, `USDT 6`, `USDC 6`, `BTC 8`, `ETH 18`. The table is pinned per compiler release from ISO 4217 minor units plus the TradeGlot crypto list (USDT 6, USDC 6, BTC 8, ETH 18 internally, displayed at 8) so that money math is deterministic across releases (decision 1.26). The full table is kept outside this file.
- `m.to_float()` loses precision when `minor` exceeds 2^53; use it for drawing or for feeding indicators, never to add back up into money.
- **Arithmetic:** `money ± money` requires the same currency; different currencies: `GLT-E0801` (compile time if both currencies are known at compile time, otherwise run-time error `GLT-E0211`). `money * S`, `money / S`, `money * pct` round with `nearest`. `money / money` gives `float`. `money ± float`: `GLT-E0803`.
- **Currency conversion:** there is no implicit conversion. Use `account.convert(m, to)` (see `data-and-trading.md`, module `account`); the rate comes from runtime data, so it is deterministic per bar or tick.
- **Comparison:** `money` with `money` of the same currency compares by `minor`; different currencies `GLT-E0802`.
- **Display:** always the full `exp` digits, thousands separators, with the currency code: `4,116.40 USD`. Drop the code with `{m:,.2f}` (through an implicit `.to_float()` inside the format, for display only).

```glot
let risk_cash = account.equity * 1%                  // money
let r = position.pnl / risk_cash                     // float (R ratio)
label.new(text = "PnL {position.pnl}")               // "1,234.50 USD"
```

### 2.7 `qty`

`qty` is a pair (`steps: int128`, `step`) in units of the symbol's quantity step.

```
fn qty(x: float | float<qty>, mode = down, symbol = symbol) -> qty
   [na: na → na (qty?)]
   [reference: Pine v6 strategy.* qty · MQL5 NormalizeDouble(lots, 2) by SYMBOL_VOLUME_STEP]
q.to_float() -> float<qty>
q.steps -> int
```

- Rounding defaults to `down` (never exceeds the desired quantity, hence never exceeds the intended risk; decision 1.24). The symbol's minimum and maximum clamps are handled by the `trade` module, not here.
- `qty ± qty`, `qty * S`, `qty / S` (rounded `down`), `qty / qty` gives `float`. `qty * price` is an error.

---
