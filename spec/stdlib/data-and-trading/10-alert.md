# Glot 1.0 Standard Library: Data, Trading, Risk, Events, Drawing: 10. `alert`

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 10. `alert`

Sends a **notification** to the user. An alert does **not** place orders and is not a control channel (10.4).

### 10.1 `alert`

```
fn alert(
    message:  string,
    freq:     AlertFreq = once_per_bar,           // once_per_bar | once_per_bar_close | all
    channels: array<Channel> = [app]              // app | webhook | telegram
) -> bool
   [stateful: remembers the bar already sent for once_per_bar*] [only: strategy, expert, indicator]
   [reference: Pine v6 alert(message, freq) · MQL5 Alert(), SendNotification(), SendMail()]
```

| `freq` | Sends when |
| --- | --- |
| `once_per_bar` | The **first time** the function is called within a bar (even an unclosed bar, `calc_on = tick`). Further calls in the same bar are dropped |
| `once_per_bar_close` | Only when the bar **closes** (`bar_state.is_confirmed`). Nothing is sent mid-bar. Recommended for signals to avoid announcing and then withdrawing (repaint) |
| `all` | Every call, rate-limited (10.3) |

- Returns `true` if the notification is **accepted for sending** (queued), `false` if dropped because of `freq` or the rate limit. It does not tell whether it reached the user.
- `message`: a UTF-8 string, at most 1,000 characters; longer is truncated. Use Glot string interpolation `"Price {close:.2f}"` (spec §2). There is **no** Pine-style `{{...}}` syntax.
- `channels`:
  - `app`: push notification and the notification inbox in the TradeGlot application (default).
  - `webhook`: a JSON `POST` to a URL the user configured in the application (the program does **not** know or set the URL). The body contains `{ "text", "program", "version", "symbol", "timeframe", "time", "mode" }`, signed with `TG-Signature` HMAC-SHA256 as in §5 of `fxbookcopy.md` (the user's own key). Retried up to 3 times.
  - `telegram`: a message to the Telegram bot the user linked in the application.
  - An unconfigured channel is skipped and logged; no error.
- **Run mode:** `backtest`: nothing is sent, only marks on the chart and a log entry; `paper`: sent, content labeled `[PAPER]`; `live`: sent, labeled `[LIVE]`.
- `alert` does not change the program's results; it has no other return value.

```glot
if long_signal { alert("Buy signal {symbol} {close:.2f}", freq = once_per_bar_close, channels = [app, telegram]) }
```

### 10.2 `alertcondition` (for `indicator`)

```
fn alertcondition(condition: series<bool>, title: string, message: string = "") -> void
   [only: indicator] [stateful]
   [reference: Pine v6 alertcondition(condition, title, message)]
```

- Declares an **alertable condition** so users can turn on "Create alert" in the application and pick the condition from a list. The function itself **sends** nothing; the application evaluates `condition` on the server or device according to the alert settings.
- Call at the top level, on every bar (`GLT-E0201`). At most 64 conditions per indicator.
- `title` ≤ 80 characters and unique within the program; `message` as for `alert`.
- Used in `strategy`/`expert`: error `GLT-E0705` (use `alert`).
- Frequency when the user creates an alert from the chosen condition in the application (`once_per_bar`, `once_per_bar_close`, `all`), with the same rate limits as 10.3.

### 10.3 Rate limits

Limits that prevent notification floods. They are counted **per run session** (one program, one chart, one user). Provisional, decision 3.12.

| Limit | Value |
| --- | --- |
| Maximum per minute | 15 notifications |
| Maximum per hour | 120 notifications |
| Maximum per day (UTC) | 1,000 notifications |
| `webhook` | 60 requests/minute; slower than 5 seconds is cancelled and logged |
| `telegram` | 20 messages/minute (per the provider's limit) |
| `message` | 1,000 characters |

- Exceeding a limit: extra notifications are dropped, `alert` returns `false`. The application merges them into one line "N notifications dropped due to limits" per minute, sent at most once.
- The limits are the same at every resource level; there is no "higher level, more notifications" (decision 1.46: limits are for safety, not for selling).

### 10.4 No orders through alerts

This is a rule, not a recommendation:

1. `alert` and `alertcondition` do **not** enter the order gate. The platform does not read the `message` content to interpret it as a buy or sell order, and there is no "order in the notification" syntax (like a TradingView webhook to a bridge).
2. An alert's webhook is sent **to the user's URL**; TradeGlot does not route it to a broker or to FxBookCopy. The application blocks webhook URLs pointing at known broker order endpoints (a blocklist maintained by TradeGlot; decision 1.46).
3. Alerts are not a way to share order signals. TGS-13 is the open format for those; TradeGlot offers no signal export.
4. To place orders: use `trade.*` in `strategy`/`expert`, which goes through the risk gate (§8) and real-money rules (§12).
5. Code converted from Pine with an `alert()` carrying an order string (such as `"buy"` for an external bridge): the converter warns `GLT-W0806`, converts it to a plain `alert`, and recommends `trade.*`.

---
