# Export tables for the exporter: Glot 0.3 to Pine v6, MQL5, MQL4

Status: draft for review · 2026-12-03 · Targets: Pine v6 and MQL5 first, MQL4 later; cTrader and NinjaScript are out of scope for 1.0 (decision 1.71). Reverse of [compatibility.md](compatibility.md).
This file says what the exporter (Glot to Pine/MQL) does with each Glot construct and stdlib function. Glot names come from the spec and the stdlib files; Pine and MQL names are the target's own spelling. Items where target behavior is uncertain are tagged "(to verify)".

## 0. How to read

### The "Level" column

| Value | Meaning |
| --- | --- |
| `exact` | The output computes the same values as Glot within the stdlib reference accuracy (README §2.6); orders match under the matching fill model (`pine` for Pine, `mt5` for MQL) |
| `approx` | The output runs, but some values or orders can differ; every difference is listed in the export report with warning `GLT-W1301` |
| `helper` | `exact`, but only through the generated helper (`glot_rt` functions inlined in the Pine script, `GlotRuntime.mqh` for MQL); with `--style idiomatic` it becomes `approx` |
| `none` | Cannot be exported; the exporter reports a `GLT-X` code (§4) at that construct and continues so the report shows the whole picture; no file is produced while any `none` remains, unless the user chooses "export with stubs" (each stub is a commented `// TODO GLT-Xnnnn` that does not compile) |

### Guarantees that never carry over (written in every export report)

| Glot guarantee | In the exported code |
| --- | --- |
| Determinism across devices, replay (§12, §17) | Not guaranteed; the target platform's own math and event order apply |
| Units (`px`, `dist`, `pct`, `money`, `qty`) checked at compile time | Erased; each variable keeps its unit as a trailing comment (`// px`) |
| Fixed-point `price` and `money` (§4.4) | `float`/`double`; order prices are rounded to the tick step with the target's own function |
| Risk gate enforced by the runtime (§9.5) | In-code guards, marked "not enforced by a TradeGlot risk gate; the user can edit them" |
| No look-ahead in strategies (§9.1) | Kept by construction (the exporter emits the non-repainting form), but the target cannot stop a user from changing it later |
| Repaint detector, 70/30 out-of-sample, walk-forward (§18) | Not available; the report says the target's tester shows in-sample results only |
| `test` blocks (§16) | Not exported; listed in the report |

### Exporter workflow

1. Compile the Glot source (must have no errors); use the typed tree with units, `simple`/`series` and call-site state.
2. Check the target capability (§1); collect every `none` before writing anything.
3. Lower Glot-only constructs: monomorphize generics, devirtualize single-implementation interfaces, inline lambdas, unroll `each` where the target allows.
4. Map each stdlib call by the tables (§2 Pine v6, §3 MQL5 and MQL4); add only the helper functions actually used.
5. Write the target file with the standard header (Glot source hash, exporter version, and the notice "Exported from Glot. Not run or verified by TradeGlot on your broker. Trading involves risk; past results do not guarantee future results."; the exported code belongs to the user), then the export report: level per line, differences, score `exact` share.
6. Round-trip check when data is available: run the export on TradingView or the MT5 Strategy Tester and compare with the Glot run (`fill = pine` or `mt5`) on the same bars.

## Section files

- [1. Language features to Pine v6, MQL5, MQL4](export/01-language-features.md)
- [2. Stdlib to Pine v6](export/02-stdlib-to-pine-v6.md)
- [3. Stdlib to MQL5 and MQL4](export/03-stdlib-to-mql5-and-mql4.md)
- [4. Not exportable list and codes](export/04-not-exportable-and-codes.md)
- [5. Open items](export/05-open-items.md)
