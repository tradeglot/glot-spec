# Glot 1.0 Core Library: Types, Operators and Utilities: 5. `time`

Part of [core.md](../core.md) (index, conventions and contents).

## 5. `time`

### 5.1 Types

- `time`: Unix milliseconds UTC, 64-bit `int`. The `time` series (the **open** time of the bar) is the built-in `series<time>`. `x.ms -> int` gives the milliseconds; `time.from_ms(ms: int) -> time` converts back. Supported range for calendar functions: years 1900 to 2200 (outside it is `GLT-E0211` in calendar functions; `time ± duration` arithmetic is not limited except by `int` overflow).
- `duration`: signed milliseconds (`30s`, `5m`, `2h`, `1d`, `250ms`). `d.ms -> int`; `d.seconds -> float`. Addition and subtraction per §1.2. A day is **a fixed 86,400,000 ms** when added to a `time` (no daylight-saving adjustment); to add calendar days use `time.add_days`.
- `timeframe`: a dedicated type `M1 M3 M5 M15 M30 H1 H2 H4 H6 H8 H12 D1 W1 MN1`, or `tf("90m")` (a compile-time constant).

### 5.2 `now` and clocks

**There is no `now()` and no system time** (spec §12): a program must give the same result when run again (backtest, replay, disputes). Time comes from data:

- `time` (the open time of the current bar) and `time_close` (the close time of the bar) are built-in series.
- `timenow: time` is the time of the latest event the VM has processed: in history it is the close time of the bar being computed; in real time it is the time of the tick or bar. This value is recorded in the replay log, so replay gives the same result (decision 1.29). Inside a higher-timeframe `on_bar(tf)`, `time` and `time_close` belong to the `tf` bar and `timenow` is the moment the block runs (`data-and-trading.md` §9.2, decision 1.128).
- In an `expert`, `on_tick(t)` has `t.time`; `on_timer` has the timer's time.

```
time_close: series<time>
   [na: last bar not yet closed: the value is the expected close time]
   [reference: Pine v6 time_close · MQL5 iTime(...) + PeriodSeconds()]
```

A bar's `time_close` = the start of the next bar on the `timeframe` grid (see §5.6; calendar day, week and month bars are computed by calendar day so their lengths vary).

### 5.3 Extracting date and time components

Every function takes `t: time` and `tz: string = "UTC"` (an IANA name, §5.5); `t` equal to `na` gives `na`. Extraction uses the **wall clock** time of time zone `tz` at instant `t`.

```
fn time.year(t: time, tz: string = "UTC") -> int          [reference: Pine v6 year · MQL5 TimeToStruct().year]
fn time.month(t: time, tz: string = "UTC") -> int         // 1 ... 12
   [reference: Pine v6 month · MQL5 TimeToStruct().mon]
fn time.day(t: time, tz: string = "UTC") -> int           // 1 ... 31
   [reference: Pine v6 dayofmonth · MQL5 TimeToStruct().day]
fn time.hour(t: time, tz: string = "UTC") -> int          // 0 ... 23
   [reference: Pine v6 hour · MQL5 TimeToStruct().hour]
fn time.minute(t: time, tz: string = "UTC") -> int        // 0 ... 59
   [reference: Pine v6 minute · MQL5 TimeToStruct().min]
fn time.second(t: time, tz: string = "UTC") -> int        // 0 ... 59
   [reference: Pine v6 second · MQL5 TimeToStruct().sec]
fn time.millisecond(t: time) -> int                       // 0 ... 999
   [reference: Pine v6 (none) · MQL5 (none)]
fn time.dayofweek(t: time, tz: string = "UTC") -> int     // ISO: 1 = Monday ... 7 = Sunday
   [reference: Pine v6 dayofweek (Sunday = 1) · MQL5 TimeToStruct().day_of_week (Sunday = 0)]
fn time.dayofyear(t: time, tz: string = "UTC") -> int     // 1 ... 366
   [reference: Pine v6 (none) · MQL5 TimeToStruct().day_of_year (from 0)]
fn time.weekofyear(t: time, tz: string = "UTC") -> int    // ISO 8601 week, 1 ... 53
   [reference: Pine v6 weekofyear · MQL5 (none)]
fn time.isoyear(t: time, tz: string = "UTC") -> int       // the year of the ISO week (differs from year at the start/end of a year)
   [reference: Pine v6 (none) · MQL5 (none)]
```

- **Day of week is ISO** (Monday is 1) in `time.*` and in session strings (decision 1.27). The constants `time.mon`, `time.tue`, `time.wed`, `time.thu`, `time.fri`, `time.sat`, `time.sun` equal `1 ... 7`. The `compat.pine` and `compat.mql5` layers convert to and from the original convention. The same convention applies to `session` (`data-and-trading.md` §3.1). The extraction functions default to `tz = "UTC"`; only `session(...)` defaults to the exchange time zone (because it knows the running symbol).
- ISO 8601 week: a week starts on Monday; week 1 is the week containing the first Thursday of the year.
- Using the same `t` many times with the same `tz` is cheap (results come from the loaded time zone rule table).

```glot
let asian_session = time.hour(time, "Asia/Ho_Chi_Minh") >= 7 and time.hour(time, "Asia/Ho_Chi_Minh") < 12
let friday_late   = time.dayofweek(time, "America/New_York") == time.fri and time.hour(time, "America/New_York") >= 15
```

### 5.4 `timestamp` and calendar arithmetic

```
fn timestamp(y: int, m: int, d: int, h: int = 0, mi: int = 0, s: int = 0, tz: string = "UTC") -> time
   [na: field out of range (month 13, Feb 31...) → GLT-E0211]
   [reference: Pine v6 timestamp · MQL5 StructToTime]
fn time.parse(s: string, tz: string = "UTC") -> time?
   [na: wrong format → na]
   [reference: Pine v6 timestamp("2026-12-02 07:00") · MQL5 StringToTime]
fn time.add_days(t: time, n: int, tz: string = "UTC") -> time
fn time.add_months(t: time, n: int, tz: string = "UTC") -> time
   [na: result outside 1900 ... 2200 → GLT-E0211]
   [reference: Pine v6 (none) · MQL5 (none)]
fn time.offset(t: time, tz: string) -> duration     // difference from UTC at t
fn time.is_dst(t: time, tz: string) -> bool
```

- `timestamp` **does not roll over** out-of-range fields (unlike Pine): `timestamp(2026, 13, 1)` is an error, to catch date arithmetic mistakes (decision 1.30).
- A nonexistent wall-clock time (daylight-saving jump, for example 02:30 on the day clocks spring forward in the US): **moves forward** by the length of the jump (02:30 becomes 03:30). A repeated wall-clock time (clocks fall back): takes the **first occurrence** (the offset before falling back) (decision 1.30).
- `time.parse` accepts `yyyy-MM-dd`, `yyyy-MM-dd HH:mm`, `yyyy-MM-dd HH:mm:ss`, `yyyy-MM-ddTHH:mm:ss` and a suffix `Z` or `±HH:MM` (when a suffix is present, `tz` is ignored).
- `add_days`, `add_months` add by **calendar day** of `tz`, keeping the wall-clock time (the 31st plus 1 month goes to the last day of the target month); the result goes through the wall-clock rules above.

```glot
let open_ny = timestamp(2026, 3, 9, 9, 30, 0, "America/New_York")   // correct after the daylight-saving change
```

### 5.5 Time zones and daylight saving

- `tz` is an IANA time zone database name (`"UTC"`, `"Asia/Ho_Chi_Minh"`, `"America/New_York"`, `"Europe/London"`), or a fixed offset `"UTC+07:00"`, `"UTC-5"`. An unknown name: error `GLT-E0211`, reported at compile time if `tz` is a constant. Name conventions follow tzdata (for example `Etc/GMT-7` means UTC+7 in POSIX).
- **The tzdata version is pinned per compiler** (for example `tzdata 2026a`) and stored in the run contract (source code + compiler version) and the `.glotpkg` package. The operating system's time zone is not read and no newer version is downloaded at run time, so the same code gives the same time on every device. When a government changes time zone rules, only a new compiler version (with new tzdata) benefits; run conformance per the version-change process.
- **Daylight saving:** `hour`, `minute`, `dayofweek`,... return the **wall clock** time at `t` per the rules of `tz` at that instant (including daylight saving). The day of the switch to daylight saving is 23 hours long, the day of falling back is 25 hours long (in wall-clock time); the repeated hour on the fall-back day gives the same `hour` twice.
- Time zone rules are embedded for 1900 to 2200; for years after the tzdata forecast horizon, the last recurring annual rule applies.

### 5.6 `timeframe`

```
fn timeframe.in_seconds(tf: timeframe = timeframe) -> int
   [reference: Pine v6 timeframe.in_seconds · MQL5 PeriodSeconds]
fn timeframe.is_intraday(tf: timeframe = timeframe) -> bool        // shorter than D1
   [reference: Pine v6 timeframe.isintraday · MQL5 (PeriodSeconds() < 86400)]
fn timeframe.is_daily(tf: timeframe = timeframe) -> bool
fn timeframe.is_weekly(tf: timeframe = timeframe) -> bool
fn timeframe.is_monthly(tf: timeframe = timeframe) -> bool
fn timeframe.from_seconds(s: int) -> timeframe
   [na: does not match a standard timeframe and is not a multiple of 60 → GLT-E0211]
fn time.bucket(t: time, tf: timeframe, tz: string = "UTC") -> time   // the open time of the `tf` period containing t
fn time.change(tf: timeframe, tz: string = "UTC") -> bool
   [stateful] [warmup: 1]
   [reference: Pine v6 timeframe.change(tf) · MQL5 (compare iTime(tf, 0) with the previous bar's value)]
```

- `in_seconds`: `M1` 60, `H1` 3,600, `D1` 86,400, `W1` 604,800, `MN1` **2,592,000 (a nominal 30 days)**; for the true length of calendar-day timeframes use `time_close - time`.
- **`time.change(tf)` is the calendar/period function (decision 1.9; `ta.new_period` is removed).** It is true on the first bar of the program that belongs to a new `tf` period, that is `time.bucket(time, tf) != time.bucket(time[1], tf)` (the first bar of the series gives `false`). Use it to detect a new higher-timeframe bar while running a smaller timeframe. Together with `session.is_first_bar(s)` it covers calendar and session periods. It is `[stateful]` (it remembers `time[1]`); compute it outside `if` branches.
- **The timeframe grid:** intraday timeframes (shorter than D1) anchor at 00:00 **UTC**, so `H4` opens at 00, 04, 08, ... UTC (independent of `tz`); `D1` anchors at 00:00 wall-clock time of `tz`; `W1` opens Monday 00:00 of `tz`; `MN1` opens on the 1st at 00:00 of `tz`. The default is `tz = "UTC"` (decision 1.28). Forex daily bars that open at 17:00 New York are configured per symbol in `symbol_info().session`, outside this file.
- `time.bucket(t, tf, tz)` uses the same grid.

```glot
let newD = time.change(D1, "America/New_York")
var dayHigh = high
dayHigh = newD ? high : math.max(dayHigh, high)
```

### 5.6.1 Sessions

The `Session` type, the constructor `session(spec, tz)`, the check `in_session(s, t)`, the built-in sessions (`session.asia`, `session.europe`...), `session.overlap`, `session.next_open`... are **defined in `data-and-trading.md` §3** (the canonical place). Here only two spellings in the `time` module are given (spec §15), with the same meaning as the canonical version:

```
fn session.parse(spec: string, tz: string = symbol_info().tz) -> Session?
   [na: wrong syntax → na; a wrong constant → GLT-E0222 at compile time]
   [reference: Pine v6 session.ismarket (string syntax "0930-1600") · MQL5 SymbolInfoSessionTrade]
fn time.in_session(t: time, s: Session | string, tz: string = na) -> bool
   [na: t na → false] [reference: Pine v6 time(timeframe.period, session) != na · MQL5 SymbolInfoSessionTrade + TimeToStruct]
fn session.contains(s: Session, t: time) -> bool
```

- `session.parse(spec, tz)` is like `session(spec, tz)` but a string with wrong syntax gives `na` instead of a run-time error (`GLT-E0211`); a wrong constant string is still compile error `GLT-E0222`. The default time zone is the exchange time zone, as with `session(...)`.
- `time.in_session(t, s, tz)` equals `in_session(s, t)` (note the reversed argument order): if `s` is a `string` it becomes `session.parse(s, tz ?? symbol_info().tz)`; if `s` is already a `Session` its own time zone is used (an extra `tz` that differs is `GLT-E0211`). `session.contains(s, t)` equals `s.contains(t)` equals `in_session(s, t)`.
- `spec` syntax, ISO days, half-open ranges, crossing midnight: `data-and-trading.md` §3.1. A start equal to the end (other than `0000-2400`) is an empty session, error `GLT-E0211` (dynamic string) or `GLT-E0222` (constant string).
- A symbol's trading sessions (exchange opening hours) are `symbol_info().session`.

```glot
input sess = session("0700-1200,1330-2300:12345", tz = "Asia/Ho_Chi_Minh")
let ok = in_session(sess)                 // same meaning: time.in_session(time, sess)
```

---
