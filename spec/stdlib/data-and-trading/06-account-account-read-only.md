# Glot 0.3 Standard Library: Data, Trading, Risk, Events, Drawing: 6. `account`: account (read-only)

Part of [data-and-trading.md](../data-and-trading.md) (index, conventions and contents).

## 6. `account`: account (read-only)

Every field is read-only. A program **cannot** change the balance, leverage, or currency. There is no deposit, withdraw, or transfer function in Glot.

### 6.1 Fields

| Field | Type | Unit | Description | [MQL5 reference] |
| --- | --- | --- | --- | --- |
| `account.equity` | `money` | account currency | Equity: balance plus unrealized profit and loss | `ACCOUNT_EQUITY` |
| `account.balance` | `money` | money | Balance (realized profit and loss only) | `ACCOUNT_BALANCE` |
| `account.initial_balance` | `money` | money | Balance at session start (backtest: configured capital; paper, live: balance at start-up or at session creation). Added for `compat.pine` | Pine `strategy.initial_capital` |
| `account.margin_used` | `money` | money | Margin in use | `ACCOUNT_MARGIN` |
| `account.margin_free` | `money` | money | Free margin | `ACCOUNT_MARGIN_FREE` |
| `account.margin_level` | `float<pct>?` | percent | `equity / margin_used`; `na` if there is no position | `ACCOUNT_MARGIN_LEVEL` |
| `account.margin_call_level` | `float<pct>?` | percent | Margin level at or below which the broker issues a margin call; `na` if the broker does not report it (decision 1.14) | `ACCOUNT_MARGIN_SO_CALL` |
| `account.stop_out_level` | `float<pct>?` | percent | Margin level at or below which the broker closes positions; `na` if not reported (decision 1.14) | `ACCOUNT_MARGIN_SO_SO` |
| `account.credit` | `money` | money | Credit granted by the broker (0 if none) (decision 1.14) | `ACCOUNT_CREDIT` |
| `account.currency` | `string` | ISO 4217 code or crypto symbol | Account currency: `USD`, `USDT`, `VND` | `ACCOUNT_CURRENCY` |
| `account.leverage` | `float` | ratio | Leverage: `500` means 1:500; `na` if the broker does not publish it (spot crypto accounts) | `ACCOUNT_LEVERAGE` |
| `account.mode` | `RunMode` | | `backtest`, `paper`, `live` (6.5) | (none) |
| `account.type` | `AccountType` | | `netting` or `hedging` per the real account or the declaration (4.11) | `ACCOUNT_MARGIN_MODE` |

Rules:

- The unit of money is the **account currency**; type `money` is a fixed-point decimal in that currency's smallest unit (cent, satoshi). `money` cannot be added directly to `float` (`GLT-E0803`).
- `equity` and `margin_*` are updated per bar (`strategy`) or per tick (`expert`, `calc_on = tick`).
- Backtest: a simulated account per the backtest configuration (initial capital, currency, leverage); `margin_*` follow the symbol's formula (`currency_margin`, `leverage`). With `account = hedging`, every position takes margin for its full volume, with no hedged-margin discount unless the symbol's catalog entry states one (`trade` §4.10, decision 1.104).
- Paper trading: a simulated account with real price data.
- Live: values are read from the broker; delayed at most by the latency of the broker's interface (usually a few hundred milliseconds).
- Margin fields (`margin_used`, `margin_free`, `margin_level`, `margin_call_level`, `stop_out_level`, `credit`) and `symbol_info().margin_long`/`margin_short` are read-only (decision 1.14).

### 6.2 A program cannot read identity or login information

Stated explicitly so users can be reassured and security reviewers can check:

- Glot has **no** field or function that returns: account number, username, password, API key, token, full name, email, address, phone number, country of residence, or the account's private server name (MQL5's `ACCOUNT_LOGIN`, `ACCOUNT_NAME`, `ACCOUNT_SERVER`, `ACCOUNT_COMPANY` **have no equivalent**).
- Sample code and converters from MQL5/MQL4 that call these functions get `GLT-E0501` (I/O is forbidden), with a hint to delete them or replace with `account.mode`.
- The only information about where execution happens is the broker name and license number shown on the **application's order ticket** (§12); it is not in program variables. `symbol_info().broker_name` is the **symbol name** at the broker, not the broker's name.
- Broker keys and tokens are kept in the application's connection layer (not inside the VM). The replay log does not contain them (spec §17).

### 6.3 `account.convert`

```
fn account.convert(m: money, to: string) -> money
   [reference: Pine v6 request.currency_rate / strategy.convert_to_account · MQL5 no direct function; computed by hand with SymbolInfoDouble(pair, SYMBOL_BID)]
```

- Converts `m` to currency `to` at TradeGlot's **reference price** (`ref_source = "tradeglot-ref"`, mid of bid/ask). Converting between two currencies with no direct pair goes through the intermediate currency `USD`.
- Backtest uses the **historical reference price at the VM's current moment** (no look-ahead); missing data: use the latest known close.
- Cannot convert (no pair): `GLT-R0401`; the function stops the session (no guessed number is returned).
- The result is rounded to the smallest unit of currency `to`, **half away from zero** (the same single rounding rule as everywhere else; decisions 1.24, 1.25).
- This value is only for **display and the program's own calculations**; real money conversion (if any) is done by the broker.

```glot
let eq_usd = account.convert(account.equity, "USD")
```

### 6.4 `fx` in the volume formula

The factor `fx` in 4.3 is `account.convert(1 unit of currency_profit, account.currency)` at the time of placing the order. For a symbol with `currency_profit == account.currency`, `fx = 1`.

### 6.5 `account.mode`: backtest, paper, live

| Mode | Prices | Fills | Money | TGS-13 messages | UI label |
| --- | --- | --- | --- | --- | --- |
| `backtest` | Historical | Per `fill` (spec §9.4) | Simulated | Not emitted | Gray/neutral |
| `paper` (paper trading) | Real time | Simulated per `fill` | Simulated | Emitted internally; exported outside only when the developer enables export. TGS-13 1.0 has no field to tell paper from live | Teal label |
| `live` | Real time | Broker | **Real money** | Emitted if export is enabled | Gold label, with a confirmation step (§12) |

- Code should run **identically** in all three modes; use `account.mode` only for display (for example drawing a "PAPER" label), not to change order logic. The compiler warns `GLT-W0804` when `account.mode` appears in the condition of a `trade.*`, because the same code must produce the same numbers (spec §0) and so the repaint detector is not fooled.
- A program **cannot** change `account.mode`. Changing the run mode is the user's action in the application.

---
