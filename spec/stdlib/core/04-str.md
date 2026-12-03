# Glot 0.2 Core Library: Types, Operators and Utilities: 4. `str`

Part of [core.md](../core.md) (index, conventions and contents).

## 4. `str`

`string` is an immutable UTF-8 string. **Indexes and lengths count Unicode characters (code points, "scalar values"), not bytes**, and not displayed grapheme clusters. Indexes start at 0. The maximum length of a string is 1,000,000 code points; exceeding it is error `GLT-E0217` (provisional, decision 3.7). There is no automatic Unicode normalization: a precomposed `"é"` and `"e" + combining acute` are two different strings; `str.normalize` is explicit (decision 1.32).

### 4.1 Basics

```
fn str.len(s: string) -> int
   [reference: Pine v6 str.length · MQL5 StringLen (UTF-16 characters)]
fn str.contains(s: string, sub: string) -> bool
   [reference: Pine v6 str.contains · MQL5 StringFind(s, sub) >= 0]
fn str.starts_with(s: string, prefix: string) -> bool
   [reference: Pine v6 str.startswith · MQL5 StringFind(s, p) == 0]
fn str.ends_with(s: string, suffix: string) -> bool
   [reference: Pine v6 str.endswith · MQL5 (compare StringSubstr)]
fn str.index_of(s: string, sub: string, from: int = 0) -> int?
   [na: not found → na] [reference: Pine v6 str.pos (gives na) · MQL5 StringFind (gives -1)]
fn str.substring(s: string, from: int, to: int = na) -> string
   [na: index outside [0, len] or from > to → GLT-E0213; to = na means to the end]
   [reference: Pine v6 str.substring · MQL5 StringSubstr]
```

- `substring(s, from, to)` is half-open `[from, to)` by code point.
- Empty strings: `contains(s, "")` is true; `index_of(s, "")` is `from`.

### 4.2 Split, join, replace

```
fn str.split(s: string, sep: string) -> array<string>
   [na: empty sep → split into single characters; result over 100,000 elements → GLT-E0217]
   [reference: Pine v6 str.split · MQL5 StringSplit]
fn str.join(parts: array<string>, sep: string = "") -> string
   [reference: Pine v6 (loop +) · MQL5 StringConcatenate]
fn str.replace(s: string, from: string, to: string) -> string        // replaces the first occurrence
   [reference: Pine v6 str.replace(source, target, replacement, occurrence = 0) · MQL5 StringReplace (replaces all)]
fn str.replace_all(s: string, from: string, to: string) -> string
   [na: empty from → GLT-E0211] [reference: Pine v6 str.replace_all · MQL5 StringReplace]
fn str.trim(s: string) -> string
   [reference: Pine v6 str.trim · MQL5 StringTrimLeft + StringTrimRight]
fn str.trim_start(s: string) -> string
fn str.trim_end(s: string) -> string
fn str.upper(s: string) -> string
   [reference: Pine v6 str.upper · MQL5 StringToUpper]
fn str.lower(s: string) -> string
   [reference: Pine v6 str.lower · MQL5 StringToLower]
fn str.repeat(s: string, n: int, sep: string = "") -> string
   [na: n < 0 → GLT-E0211; result over 1,000,000 code points → GLT-E0217]
   [reference: Pine v6 str.repeat · MQL5 (loop)]
fn str.pad_left(s: string, width: int, fill: string = " ") -> string
fn str.pad_right(s: string, width: int, fill: string = " ") -> string
   [na: fill must be exactly 1 code point, otherwise GLT-E0211; if width ≤ len the string is unchanged]
   [reference: Pine v6 (none) · MQL5 (none)]
```

- `trim*` strips characters with the Unicode `White_Space` property.
- `upper`, `lower`: case mapping is **Unicode default, not locale-specific (no locale)**, with the Unicode version pinned per compiler. Multi-character mappings (for example `ß` to `SS`) follow the Unicode tables.
- `str.replace` replaces only the first occurrence (unlike MQL5 `StringReplace`; conversion uses `replace_all`).

### 4.3 Conversion

```
fn str.to_number(s: string) -> float?
   [na: not a valid decimal number → na]
   [reference: Pine v6 str.tonumber · MQL5 StringToDouble]
fn str.to_string(x: T) -> string             where T: any type that has a display form
   [reference: Pine v6 str.tostring · MQL5 DoubleToString, IntegerToString, TimeToString]
```

- `to_number` recognizes `[+-]?` digits `[.digits]?` `[eE[+-]?digits]?`; it does not accept leading or trailing whitespace, underscores, thousands separators, `nan`, `inf`, or the `0x` prefix. Conversion uses correct (nearest) rounding so `"0.1"` gives exactly the `float` nearest 0.1. To trim whitespace use `to_number(str.trim(s))`. Returns an unlabeled `float`; for a `price` use `price(...)`.
- `to_string(x)` gives the same result as unformatted interpolation `"{x}"` (§4.4.3). The result by type: `int` decimal; `float` shortest form that reads back exactly; `bool` is `true`/`false`; `price`, `money`, `qty` per §2; `time` as `2026-12-02T07:00:00Z`; `duration` as `1h30m`; `enum` is the name; `na` is `na`.

### 4.4 Formatting and interpolation

#### 4.4.1 String interpolation

`"Price {close:.2f}"`: between `{` and `}` is an expression, optionally followed by `:` and a format specification. The expression is evaluated every time the string is evaluated (it is not fixed per bar). To print a literal `{` write `\{`; a lone `}` needs no escape.

```glot
let msg = "XAU {close:,.2f} | RSI {rsi:.1f} | risk {risk:%}"
// "XAU 4,116.40 | RSI 62.3 | risk 1.0%"
```

#### 4.4.2 Format specification

```
[[fill]align][sign][0][width][,][.precision][type]
```

| Component | Values |
| --- | --- |
| `fill` | any one code point (default space) |
| `align` | `<` left, `>` right (default for numbers), `^` center |
| `sign` | `+` always show the sign; `-` only negative numbers (default); space = a space before positive numbers |
| `0` | pad with 0 after the sign (numbers only) |
| `width` | minimum width, counted in code points |
| `,` | comma thousands separator, period decimal separator (international style) |
| `.precision` | number of digits after the decimal point (`f`, `e`, `%`) or maximum number of code points (`s`) |
| `type` | `d` integer, `f` fixed, `e` scientific, `%` percent, `s` string |

- `:.2f` fixed 2 digits: `3.14159` gives `3.14`. Rounding is **exact on the true binary value**, and an exact tie goes away from 0 (`0.125` with `.2f` gives `0.13`; `2.675` gives `2.67` because the true value is below 2.675).
- `:,` enables the thousands separator: `1234567.891` with `:,.2f` gives `1,234,567.89`; for an integer `{n:,}` gives `1,234,567`.
- `:%` multiplies by 100 and appends `%`: `0.015` gives `1.5%` by default (the default `precision` for `%` is the shortest exact form, at most 10); `{x:.1%}` gives `1.5%`; `{x:.0%}` gives `2%` (1.5 rounds away from 0). For a `float<pct>`, `{p:%}` displays exactly as written (`1.5%`).
- `:e` gives the form `1.5e-7`; `precision` is the number of digits after the point.
- A `type` that does not match the value (`{"abc":d}`) is run-time error `GLT-E0211`; so is a `precision` outside `[0, 30]`. The compiler reports early when the type is known.
- A `na` value always prints `na` (ignoring every specification, but still respecting `width`).

#### 4.4.3 Default formatting (no `:...`)

| Type | Display |
| --- | --- |
| `int` | decimal, no thousands separator |
| `float` | shortest form that reads back exactly (shortest round-trip, like Ryu); scientific form when `\|x\| < 1e-5` or `≥ 1e16` |
| `price` | digits per the price step, thousands separator (`4,116.40`) |
| `money` | full digits per the currency, thousands separator, with the code (`4,116.40 USD`) |
| `qty` | digits per the quantity step, thousands separator |
| `time` | ISO 8601 UTC `2026-12-02T07:00:00Z` (with `.SSS` if the milliseconds are non-zero) |
| `duration` | `1h30m`, `5m`, `250ms`, `-30s` |
| `color` | `#RRGGBB` or `#RRGGBBAA` |
| `timeframe` | `M15`, `H4` |
| `bool`, `symbol`, `enum` | `true`/`false`, canonical `TG:...` code, name |
| `na` | `na` |

#### 4.4.4 Formatting functions

```
fn str.format(fmt: string, ...args) -> string
   [na: number of `{}` does not match the number of arguments, or an index out of range → GLT-E0211]
   [reference: Pine v6 str.format · MQL5 StringFormat]
fn str.format_time(t: time, fmt: string = "yyyy-MM-dd HH:mm:ss", tz: string = "UTC") -> string
   [na: t na → "na"; unknown tz → GLT-E0211]
   [reference: Pine v6 str.format_time · MQL5 TimeToString]
fn str.format_price(p: price | float<px>, thousands: bool = true, symbol = symbol) -> string
   [na: na → "na"] [reference: Pine v6 str.tostring(x, format.mintick) · MQL5 DoubleToString(x, _Digits)]
fn str.format_money(m: money, thousands: bool = true, code: bool = true) -> string
   [na: na → "na"] [reference: Pine v6 (none) · MQL5 DoubleToString(x, 2)]
```

- `str.format("{0} / {1:.2f}", a, b)`: slots `{}` in order or `{n}` by 0-based index; the same format specification as §4.4.2. Use it when the format is built at run time; interpolation `"{...}"` is the main way.
- `format_time` tokens: `yyyy` `yy` year; `MM` 2-digit month; `MMM` Jan...Dec; `MMMM` January...December; `dd` day; `ddd` Mon...Sun; `dddd` Monday...Sunday; `HH` hour 00-23; `hh` hour 01-12; `mm` minute; `ss` second; `SSS` milliseconds; `a` AM or PM; `Z` `+0700`; `ZZ` `+07:00`; `VV` IANA time zone name. Text in single quotes is literal (`"yyyy-MM-dd'T'HH:mm"`). Month and weekday names are always English, not locale-dependent (to stay deterministic); localized display is the app layer's job (decision 1.32).
- `format_price(p)` with `p` of type `float<px>` first rounds to the price step with `nearest`.

### 4.5 Regular expressions

```
fn str.is_match(s: string, pattern: string) -> bool
   [na: invalid pattern or over the limits → GLT-E0211 (compile time if the pattern is a constant)]
   [reference: Pine v6 (none) · MQL5 (none)]
fn str.match(s: string, pattern: string) -> array<string>?
   [na: no match → na]
   [reference: Pine v6 str.match · MQL5 (none)]
fn str.find_all(s: string, pattern: string, limit: int = 1000) -> array<string>
   [na: limit over 100,000 → GLT-E0217]
fn str.replace_regex(s: string, pattern: string, to: string) -> string
```

- **Engine: RE2 syntax, run by an automaton (Pike VM), linear time in `string length × pattern length`, no backtracking.** Backreferences (`\1`) and lookahead/lookbehind (`(?=` `(?!` `(?<=`) are not supported. A pattern containing them is `GLT-E0211`.
- Match priority for groups is Perl-style (leftmost-first, as in RE2's default). The flags `(?i)` `(?s)` `(?m)` `(?U)` are supported; classes `\pL` `\p{Greek}` follow the pinned Unicode version (decision 1.31).
- Limits: pattern length ≤ 1,000 code points, number of capture groups ≤ 32, repetition `{n,m}` with `m ≤ 1,000`. Match cost counts toward the VM step limit (spec §13), at most `len(s) × len(pattern)` steps.
- `match` returns an array: element 0 is the whole match, element `i` is capture group `i`; a group that did not participate is an empty string (decision 1.31).
- `replace_regex`: `to` supports `$0`, `$1` ... for groups; `$$` for a literal `$`.
- A constant pattern is compiled when the program is compiled.

### 4.6 `bytes`

`bytes` is an immutable byte sequence (decision 1.8). It exists so that binary output has a real type (there is no `any`); for example `Replay.export_report(format)` returns `string` for `html` and `json`, and `bytes` for `pdf` (`ml-and-testing.md` §5.1). Indexes and lengths count bytes.

```
fn bytes.len(b: bytes) -> int
fn bytes.slice(b: bytes, from: int, to: int = na) -> bytes
   [na: index outside [0, len] or from > to → GLT-E0213; to = na means to the end]
fn bytes.to_base64(b: bytes) -> string
```

- `slice(b, from, to)` is half-open `[from, to)` by byte and returns a new `bytes` value.
- `to_base64` uses the standard Base64 alphabet with `=` padding.

---
