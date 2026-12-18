# Export tables: 4. Not exportable list and codes

Part of [export.md](../export.md) (index, levels and workflow).

## 4. Not exportable list and codes

The exporter marks the construct in the report and keeps going, so the user sees the whole picture. `GLT-X` codes are exporter codes (proposed), separate from compiler codes `GLT-E` and converter codes `GLT-C`. `{line}`, `{name}`, `{target}` are filled in at display time.

### 4.1 Codes that stop the export (`GLT-X`)

| Code | Target | Kind | Message | Hint |
| --- | --- | --- | --- | --- |
| `GLT-X0101` | Pine | Dynamic dispatch on an `interface` with several implementations | Line {line}: `{name}` is called through an interface with several implementations; Pine has no dynamic dispatch. | Use an `enum` and a `match`, or export to MQL5 |
| `GLT-X0102` | Pine | Lambda stored or passed where it cannot be inlined | Line {line}: the lambda in `{name}` cannot be inlined, and Pine has no function values. | Replace the lambda with a named `fn` |
| `GLT-X0103` | Pine | Recursive function | Line {line}: `{name}` calls itself; Pine does not allow recursion. | Rewrite with a loop |
| `GLT-X0201` | Pine | `expert` with `on_tick`, `on_timer`, `on_trade` or several `on_bar` blocks | Line {line}: Pine strategies run once per bar and have no `{name}` event. | Move the logic into one `on_bar` of the chart timeframe, or export to MQL5 |
| `GLT-X0202` | Pine | `account = hedging` in a `strategy` or `expert` | Pine strategies are netting only; hedging cannot be reproduced. | Use `account = netting`, or export to MQL5 or MQL4 |
| `GLT-X0203` | Pine | `trade.*` on a symbol other than the chart symbol | Line {line}: Pine strategies can only trade the chart symbol. | Export one script per symbol, or export to MQL5 |
| `GLT-X0204` | Pine | `each` with `align = skip` or `align = na` | Line {line}: Pine aligns other symbols by filling forward only. | Use `align = fill_forward` |
| `GLT-X0205` | Pine | Tick data (`t.bid`, `t.ask`, `data.tick`) | Line {line}: Pine has no bid and ask prices. | Use `close`, or export to MQL5 |
| `GLT-X0206` | Pine, MQL | `symbol_info()` field with no equivalent in the target | Line {line}: `{name}` has no equivalent in {target}. | Turn it into an `input` |
| `GLT-X0301` | Pine, MQL4 | Glot ML model (`ml.load`) | Line {line}: {target} cannot run ONNX models. | Export to MQL5, or remove the model |
| `GLT-X0401` | All | Imported library whose license forbids redistribution | `import "{name}"`: the license does not allow its source to be copied into the export. | Ask the author, or replace the library |
| `GLT-X0402` | All | No source: a marketplace `.glotpkg` or a library available only as a package | `{name}` has no source code to export. | Export only code you own as source |
| `GLT-X0403` | All | Source does not compile | The file has compile errors; only code that compiles can be exported. | Fix the `GLT-E` errors first |
| `GLT-X0404` | Pine | A hard target limit is exceeded (for example more plots than Pine allows) | The script needs {n} `{name}`; Pine allows {max}. | Split the script or reduce outputs |

### 4.2 Warnings (`GLT-W13xx`)

| Code | Meaning | Hint |
| --- | --- | --- |
| `GLT-W1301` | Exporter: behavior differs from Glot (level `approx`): sizing at signal time, ATR at signal time, random sequence, dropped `max_slippage`, MT5 indicator formula in `idiomatic` style, ONNX not bit-identical, risk guard not enforced by a risk gate | Read the differences in the export report; compare a backtest on the target with the Glot run |
| `GLT-W1302` | Exporter: the script is close to a soft target limit (Pine request calls, loop time, `max_bars_back`, compile size); history depth warns from a literal index or `history` cap of 4,000 (decision 1.116) | Test on the target; simplify if it fails |
| `GLT-W1303` | Exporter: MQL code reads another timeframe or symbol; the terminal must have that history loaded | Open the chart or call the history download once before running |
| `GLT-W1304` | Exporter: `reason` is longer than the MQL order comment limit (31 characters) and was truncated | Shorten `reason` |
