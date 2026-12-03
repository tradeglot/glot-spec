# Glot 0.2 Standard Library: Data, Trading, Risk, Events, Drawing: 3. `session`: trading sessions and market hours

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 3. `session`: trading sessions and market hours

The `Session` type describes a set of moments that are "inside the session". It is a value type, compared by content.

### 3.1 Session string syntax

```
fn session(spec: string, tz: string = symbol_info().tz) -> Session
   [reference: Pine v6 input.session("0930-1600:12345"), time(timeframe.period, session, timezone), session.ismarket · MQL5 SymbolInfoSessionTrade, TimeToStruct]
```

Form `"HHMM-HHMM[:days]"`, with several segments separated by commas:

| Example | Meaning |
| --- | --- |
| `"0900-1500"` | Every day from 09:00 to 15:00 (15:00 excluded) |
| `"0900-1500:12345"` | Monday to Friday |
| `"0900-1200,1300-1700:12345"` | Two segments in a day (lunch break) |
| `"2200-0600"` | Crosses midnight: from 22:00 today to 06:00 the next day. The day in `:days` is the **starting day** |
| `"0000-2400"` | The whole day |
| `"24x7"` | Always open (crypto) |

Rules:

1. **Hours** use the 24-hour clock, `HHMM`, `HH` 00–23, `MM` 00–59; `2400` is allowed only as an end time.
2. **Days** are the digits `1` to `7`, **1 = Monday, 7 = Sunday** (ISO 8601). This differs from Pine, where 1 = Sunday. The `compat.pine` layer converts automatically. Omitting `:days` means every day (decision 1.27).
3. **Time zone `tz`** is an IANA name. **Default: the exchange time zone** of the running symbol (`symbol_info().tz`), not the user's machine time and not the broker server time. Unlike the time-splitting functions `time.hour`, `time.dayofweek`... (`core.md` §5.3), which default to `UTC` because they do not know which symbol is running, both groups use the **ISO convention, Monday = 1**. `session.parse(spec, tz)` and `time.in_session(t, s)` in `core.md` are alternative spellings of `session(spec, tz)` and `in_session(s, t)` here (same default time zone). Daylight saving time is handled automatically. A non-existent moment (clock jump forward) counts as absent; a moment that occurs twice (clock set back) counts as inside the session both times.
4. **Portability score:** a `strategy`/`expert` using `session` without writing `tz` gets warning `GLT-W0803`; spec §19 deducts 10 points for depending on the broker server time (here, depending on an implicit default).
5. A malformed string: `GLT-E0222` at compile time (constant string) or `GLT-E0211` at run time.
6. `input` of type `session` (spec §8): `input sess = session("0700-2300", tz = "Asia/Ho_Chi_Minh")`.

### 3.2 Check functions

```
fn in_session(s: Session, t: time = time) -> bool
```
`true` if moment `t` is inside session `s`, in the time zone of `s`. By default `t` is the **open time of the current bar**. Use `time_close` to check at close: `in_session(s, time_close - 1)`. Calling it as `s.contains(t)` also works. [reference: Pine `time(tf, session) != na` · MQL5 hand-written with `TimeToStruct`]

```
fn is_market_open(symbol: symbol = symbol, t: time = timenow) -> bool
```
`true` if the **exchange is open** for this symbol at `t`, taking into account the regular session, holidays, and the broker's current trading status (for paper and live runs, the symbol's `trade_mode`). By default `t` is the VM's current time (`timenow`, per bar or tick, spec §12). [reference: Pine `session.ismarket` · MQL5 `SymbolInfoInteger(SYMBOL_TRADE_MODE)` + `SymbolInfoSessionTrade`]

```
fn session.next_open(symbol: symbol = symbol, t: time = timenow) -> time
fn session.next_close(symbol: symbol = symbol, t: time = timenow) -> time
```
The next open/close moment per the published schedule. None within the next 14 days: `na`. The holiday calendar is known in advance, so this is not look-ahead.

```
fn session.is_holiday(symbol: symbol = symbol, t: time = timenow) -> bool
fn session.holiday_name(symbol: symbol = symbol, t: time = timenow) -> string?
```
Exchange holidays per the exchange calendar (§3.4). `is_holiday` is `true` if the whole day (in the exchange time zone) is closed.

```
fn session.overlap(a: Session, b: Session) -> Session
fn session.union(a: Session, b: Session) -> Session
fn session.not(a: Session) -> Session
```
Intersection, union, complement. For example the overlap hours between Europe and the US.

```
fn session.bars_since_open(s: Session) -> int
   [stateful]
```
Number of bars since session `s` last opened (0 at the first bar of the session); `na` outside the session.

```
fn session.is_first_bar(s: Session) -> bool
   [stateful]
```
`true` on the first bar of each new occurrence of session `s` (equivalent to `session.bars_since_open(s) == 0`); `false` outside the session. Together with `time.change(tf, tz)` (`core.md` §5.6) it replaces the removed `ta.new_period` (decision 1.9). Example: reset a daily counter with `if session.is_first_bar(session.europe) { count = 0 }`.

```
fn session.is_last_bar(s: Session) -> bool
   [reference: Pine v6 session.islastbar, session.islastbar_regular]
```
`true` on the bar that reaches the end of the current occurrence of session `s`: the bar opens inside the session and its `time_close` is at or after the session's end. Decided from the bar's own times, so it needs no look-ahead; on bars that do not line up with the session end (for example H4 bars and a session ending at 16:30) it is `true` on the bar that contains the end (decision 1.56).

```
fn session.is_premarket(s: Session = symbol_info().session) -> bool
fn session.is_postmarket(s: Session = symbol_info().session) -> bool
   [reference: Pine v6 session.ispremarket, session.ispostmarket]
```
`true` when the bar opens on a trading day of `s` before the session opens (`is_premarket`) or after it closes (`is_postmarket`). Data without extended-hours bars never has such bars, so both are `false` there; 24/7 symbols have no pre- or post-market (decision 1.56).

### 3.3 Built-in Asia, Europe, US sessions

Each session carries the exchange's local time zone, so daylight saving time is automatically correct; no seasonal adjustment is needed. Hours are exchange local time (decision 1.41).

| Constant | String | Time zone | Notes |
| --- | --- | --- | --- |
| `session.asia` | `"0900-1500:12345"` | `Asia/Tokyo` | Tokyo time, Monday to Friday |
| `session.europe` | `"0800-1630:12345"` | `Europe/London` | London time; has daylight saving |
| `session.us` | `"0800-1700:12345"` | `America/New_York` | New York time, forex convention |
| `session.us_equity` | `"0930-1600:12345"` | `America/New_York` | US equities hours |
| `session.sydney` | `"1000-1600:12345"` | `Australia/Sydney` | Has daylight saving (opposite season) |
| `session.always` | `"24x7"` | `UTC` | |

```glot
let london_ny = session.overlap(session.europe, session.us)
if in_session(london_ny) { ... }
```

These hours deliberately follow **local exchange opening times** rather than "common forex hours" in fixed UTC, because the same strategy running in two quarters (with and without daylight saving) must see the same session.

### 3.4 Holidays and calendar

- Each exchange has a calendar of holidays and shortened trading days in the catalog (`/v1/instruments` with `calendar`). The runtime uses this calendar for `is_market_open`, `session.is_holiday`, `session.next_*`.
- Holidays do **not** change `in_session(s)` for a user-defined session: `in_session` looks only at the time. To exclude holidays: `in_session(s) and not session.is_holiday()`.
- Shortened trading days (for example a 13:00 close) are taken into account by `is_market_open`; `in_session` does not.
- Crypto: `is_24x7 = true`; `is_market_open` is always `true` unless the broker reports maintenance (`trade_mode`).
- Missing calendar data (new symbol, unfamiliar exchange): `session.is_holiday` returns `false` and `symbol_info().calendar_known = false`. This risk is recorded in the report; the risk gate (§8) still checks hours through `trading_hours`.

---
