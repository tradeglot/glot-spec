# Glot 0.3 Error Code Registry

Status: draft for review · 2026-12-02 · The single registry for every `GLT-*` code in the specification set. The short table in spec §14 is only an excerpt; when they differ, this registry (and the defining location in column 3) wins.

Prefixes: `E` compile error (some `E` codes are also used for run-time errors, noted in the meaning), `W` warning, `R` rejection reason or run-time error of an order or session, `C` Pine/MQL converter code (kept separate from compile codes), `X` Glot to Pine/MQL exporter code. Each code has exactly one meaning. Codes `R2001` and `R2103` are reserved and left empty. Section numbers in the "Defined in" column are per file; "A.1" and "A.2" are Appendix A of `data-and-trading.md`.

Where a diagnostic points in the source (line and column) is defined in spec §14 (decision 1.105).

Rule for adding a new code: pick a free number in the matching range, write the definition in the source file, then add one row to this registry (never change the meaning of an existing code). The old test codes `E1002` to `E1005` were renumbered to `E1006` to `E1009`; `GLT-E1002` now means only "missing `reason`".

## E00xx: Compile errors: syntax

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0001` | Syntax error: the source does not match the grammar; the message names the expected token and the position. Also an unsupported version line (accepted: `glot 0.2`, `glot 0.3`, `glot 1.0`; decision 1.129) | spec §1, §14, `grammar.ebnf` | Fix the source at the reported line and column; declare `glot 1.0` |
| `GLT-E0002` | Unknown name: a name not declared in scope and not in the standard library, an unknown module member (`ta.emaa`), or an unknown named argument. The message gives the nearest known name in scope: smallest edit distance (insert, delete, replace, swap of two neighbors), at most 2, ties in alphabetical order; no suggestion when nothing is that close. Reserved I/O names report `GLT-E0501` instead (decision 1.77) | spec §14 | Use the suggested name, or declare the name before use |
| `GLT-E0003` | Type mismatch: a value's type is not the one its place requires (argument, assignment, return value, `if` or `while` condition, operand, `match` arm). The message names the expected and the found type. A mismatch only in the unit label keeps `GLT-E0801`, `GLT-E0802` or `GLT-E0803` (decision 1.77) | spec §14 | Convert explicitly (`float(x)`, `int(x)`, `str.to_string(x)`, `price(x)`) or pass a value of the expected type |

## E01xx: Compile errors: look-ahead protection

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0101` | `lookahead = on` in a `strategy` or `expert` (written directly, or inferable at compile time) | spec §14; `data-and-trading.md` §2.6, A.1 | Use `lookahead = off`; if it is only needed for drawing, switch to `indicator` |
| `GLT-E0102` | A value taken from a not-yet-closed higher-timeframe bar flows into a `trade.*` condition or an `on_*` handler | spec §14; `data-and-trading.md` §2.6, A.1 | Use `[1]` or `lookahead = off`; do not use library functions with `lookahead = on` |

## E02xx: Compile and run-time errors: stateful functions, indexes, parameters, sizes, symbols and sessions

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0201` | Stateful function called in an `if` or `match` branch, a loop, the right side of `and`, `or`, `??`, or a branch of `?:` | spec §7.1, §14; `README.md` §1; `core.md` §1.6 | Compute outside the branch and use the result; for converted code that intentionally relies on the old Pine behavior, wrap in `@conditional_state` |
| `GLT-E0202` | Dynamic history index without a cap | spec §14; `core.md` §1.7 | Use `history(x, max = N)` |
| `GLT-E0210` | Invalid length parameter at compile time (less than 1, or less than the function's minimum; an `on_timer` period under 1 second or not a whole number of seconds) | `README.md` §3; `ta.md`; `data-and-trading.md` §9.2 | Fix `len` to match the domain in the function signature |
| `GLT-E0211` | Invalid parameter at run time (out of domain, unknown time zone, bad regex pattern, nonexistent date, bad `session` string, modifying a structure while iterating, mixed currencies...) | `README.md` §3; case list in `core.md` §11 | Check the value domain before calling; use the `try_*` variant or `na` where available |
| `GLT-E0212` | Parameter must be `simple` (constant across bars) but changes per bar | `README.md` §3; `data-and-trading.md` §2.1, A.1 | Use a constant or an `input` |
| `GLT-E0213` | Index out of range (array, table cell, substring) | `README.md` §3; `core.md` §4, §7; `data-and-trading.md` §11.7 | Check `size()` first; use `get_or` for arrays |
| `GLT-E0214` | Integer (`int`) division or remainder by 0 | `README.md` §3; `core.md` §1.5, §3.3 | Check the denominator, or use `math.safe_div` |
| `GLT-E0215` | Key not found in `map` when read with `m[k]` | `README.md` §3; `core.md` §8 | Use `map.get`, `get_or` or `contains` first |
| `GLT-E0216` | Matrix dimension mismatch (or row or column index out of range) | `README.md` §3; `core.md` §9 | Check `rows` and `cols` before the operation |
| `GLT-E0217` | Size limit exceeded (array, `map`, `matrix` over 100,000 elements; string over 1,000,000 code points; `table.new` over 20 columns or 50 rows) | `README.md` §3; `core.md` §11 | Reduce the size, remove old elements, compute over a sliding window |
| `GLT-E0218` | 64-bit integer overflow, or a `float` to `int` conversion outside the representable range | `README.md` §3; `core.md` §11 | Use `float`, reduce the magnitude, check the domain before computing |
| `GLT-E0219` | Reference cycle between `class` instances (reported where detectable at compile time) | `core.md` §10.2 | Use `weak<T>` for the back-reference |
| `GLT-E0221` | Canonical code `TG:...` is not in the catalog | `data-and-trading.md` §2.4, A.1 | Check the symbol name |
| `GLT-E0222` | Syntax error in a constant `session(...)` string | `data-and-trading.md` §3.1, A.1 | See the syntax in `data-and-trading.md` §3.1 |
| `GLT-E0223` | Exceeded the resource level's limit of distinct `data.series` | `data-and-trading.md` §2.5, A.1 | Reduce the number of symbols or timeframes, or run at a higher resource level |
| `GLT-E0224` | A `class` does not implement an `interface` it names: missing method, or a signature that differs | `core.md` §10.4 | Add the method with exactly the interface's parameter and return types |
| `GLT-E0225` | Misplaced `self` (not the first parameter, or outside a `class` or `interface` body), or a name used twice in one class | `core.md` §10.2 | Move `self` first, or rename one of the members |

## E03xx: Compile errors: `trade.*` order parameters

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0301` | `risk_pct` without `sl` | spec §14; `data-and-trading.md` §4.2 | Add `sl` |
| `GLT-E0311` | `price` or `trigger` supplied with a `type = market` order (the literal `na` counts as not supplied); compile time when `type` is a literal, run time when it is computed (decisions 1.109, 1.110) | `data-and-trading.md` §4.2, A.1 | Remove `price` and `trigger` |
| `GLT-E0312` | Pending order missing `price` (or `trigger` for `stop_limit`), or given as `na`; compile time when `type` is a literal, run time when it is computed (decision 1.110) | `data-and-trading.md` §4.2, A.1 | Add `price` (and `trigger`) |
| `GLT-E0313` | `dist.r(n)` or `r(n)` used outside a context that has `sl` | `data-and-trading.md` §4.4, §7.1, A.1 | Add `sl` to the order, or use another kind of distance |
| `GLT-E0314` | `tp` levels out of order (must move progressively farther), or percentages total more than 100% | `data-and-trading.md` §4.5, A.1 | Reorder the levels, reduce the percentages |
| `GLT-E0315` | `trail(...)` missing or has an extra `dist`/`follow` (exactly one is required) | `data-and-trading.md` §4.6, A.1 | Choose one of the two |
| `GLT-E0316` | `trade.close` given both `fraction` and `qty` | `data-and-trading.md` §4.14, A.1 | Choose one of the two |

## E04xx: Compile and run-time errors: resource limits

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0401` | Exceeded the VM resource limits for the resource level (compute steps, memory, `on_init` time, checkpoint size, model run cost) | spec §13, §14; `data-and-trading.md` §9.2, §9.5; `ml-and-testing.md` §1.2, §1.6 | See the performance report and fix the most expensive spot, or run at a higher resource level |
| `GLT-E0402` | `universe` lists more symbols than the resource level allows (3 / 10 / 50 for levels 1 / 2 / 3). A literal list of more than 50 symbols is a compile error at every level; a list within 50 but above the running level's limit does not start at that level (decision 1.79) | spec §9.7, §13 | Split the basket into several programs, or run at a higher resource level |

## E05xx: Compile errors: forbidden I/O

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0501` | Forbidden I/O (decision 1.76). It covers: (1) files: reading, writing or listing the file system; (2) network: sockets, HTTP, web requests, mail and push sends other than `alert`; (3) processes: starting a process, a shell or a native library (DLL import); (4) environment: environment variables, terminal or machine information, and the logged-in account's identity (login, name, server, company; `data-and-trading.md` §6.2); (5) wall clock: local or system time, tick counters, sleeping (`time` and `timenow` come from the VM and are allowed); (6) `ml.load` with a path outside the package (absolute, `..`, URL). The namespaces `file`, `fs`, `net`, `http`, `socket`, `os`, `process`, `env`, `clock`, `system` are reserved and report this code; so do the matching Pine and MQL5 functions in converted code | spec §12, §14; `data-and-trading.md` §6.2, A.1; `ml-and-testing.md` §1.2 | Remove it, or use `data.*`, `time`, `timenow`, `on_timer`, `alert`; put the model in the `.glotpkg` package |

## E06xx: Compile errors: drawing

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0611` | `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` called in a branch or loop; call sites must be static (decision 1.75) | `data-and-trading.md` §11.1, A.1; `core.md` §8 | Call at the top level, once per bar; draw a variable number of values with `label` or `table` |
| `GLT-E0612` | `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` in an `expert` but outside `on_bar` of the chart timeframe | `data-and-trading.md` §11.1, A.1 | Place it in `on_bar(tf)` where `tf` equals the chart timeframe |
| `GLT-E0613` | Exceeded the allowed count of `plot*`, `hline`, `fill`, `bgcolor`, `barcolor` | `data-and-trading.md` §11.2, §11.7, A.1 | Merge or remove some drawing calls |
| `GLT-E0614` | `offset < 0` (drawing backward) in a `strategy` or `expert` | `data-and-trading.md` §11.8, A.1 | Use `offset >= 0`; backward drawing is allowed only in `indicator` |

## E07xx: Compile errors: program kind and events

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0701` | `trade.*` or a `risk` block (only for `strategy`, `expert`) inside an `indicator` | spec §14; `data-and-trading.md` §0, §4, §8, A.1 | Change to `strategy` |
| `GLT-E0702` | `on_*` used outside an `expert` | `data-and-trading.md` §9, A.1 | Change to `expert`, or use the per-bar program body |
| `GLT-E0703` | Duplicate declaration of an `on_*` block (at most one block per event, except `on_bar(tf)` per timeframe and `on_timer(every)` with at most 4 periods) | `data-and-trading.md` §9.1, A.1 | Merge the duplicate blocks |
| `GLT-E0704` | `expert` with no `on_*` block | `data-and-trading.md` §9.1, A.1 | Add at least one `on_*` block |
| `GLT-E0705` | `alertcondition` used outside an `indicator` | `data-and-trading.md` §10.2, A.1 | Use `alert` |
| `GLT-E0706` | `each s in universe`, or `count`, `all`, `any` over `universe`, in a program that declares no `universe` (decision 1.79) | spec §9.7 | Add `universe = [...]` to the program declaration, or loop over an array with `for` |

## E08xx: Compile errors: units

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0801` | Operation with the wrong units (for example `px + unlabeled variable`, `px + px` not divided back by its weight, `px * px`); a literal next to a labeled value takes its label and is not an error (decisions 1.72, 1.73) | spec §4.4, §14; `core.md` §1.2, §2.1 | Check the formula; use an explicit label escape (`.raw`, `as_px`) only if truly needed |
| `GLT-E0802` | Comparison of two values with different units (or different currencies), or of a labeled value with an unlabeled variable; a literal takes the other side's label (decision 1.74) | spec §4.4, §14; `core.md` §1.6, §2.1 | Same as `GLT-E0801` |
| `GLT-E0803` | Adding `money` to `float` | spec §14; `core.md` §1.2 | `money(x, currency)` or `.to_float()` |

## E09xx: Errors: machine learning

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E0901` | ONNX model uses an operator or data type outside the allowed list (including random operators, training-mode `Dropout`, float types other than `float32`/`float64`, a `Cast` to a type outside the list, and `int32`/`int64` tensors outside shapes, axes and indices; decisions 1.85, 1.86) | spec §10, §14; `ml-and-testing.md` §1.2, §1.7 | Re-export the model using only allowed operators and types |
| `GLT-E0902` | A file in the model package does not match its hash in `SHA256SUMS`, or `model.onnx` does not match the manifest (decision 1.119) | `ml-and-testing.md` §1.1, §1.2 | Repackage the model with the SDK; never edit files in the package by hand |
| `GLT-E0903` | `model.onnx` larger than 50 MB uncompressed, or the `.glotml` file larger than 54 MB (decision 1.119) | `ml-and-testing.md` §1.1, §1.2 (limit in spec §10) | Shrink the model (fewer trees, fewer layers) and re-export |
| `GLT-E0904` | Invalid input to `Model.predict`/`predict_proba`/`Scaler` at run time (wrong length, `na` when `allow_na = false`, `predict_proba` on a regression model), or an `na` or non-finite `params` value in `ml.features.spec` | `ml-and-testing.md` §1.3, §1.5, §2.9, §3 | Provide all `F` features per `input_shape`; handle `na` before the call |
| `GLT-E0905` | A series fed into `predict` depends on a not-yet-closed bar (future-data leakage) | `ml-and-testing.md` §2.10 | Use only closed bars or index `[1]` onward; use higher timeframes through `data.series(..., lookahead = off)` |
| `GLT-E0906` | The model's `oos_range` overlaps or precedes `train_range` | `ml-and-testing.md` §2.10 | Retrain with the out-of-sample segment placed after the training segment |
| `GLT-E0907` | Model package content unreadable or invalid: the `.glotml` does not follow the archive format (not a ZIP archive, an entry other than `model.onnx`, `meta.json`, `scaler.json`, `report.json` and `SHA256SUMS`, a duplicate entry or a folder, a compression method other than stored or deflate, a size or CRC-32 mismatch, a JSON file over 1 MB, a malformed `SHA256SUMS`); `meta.json` or `SHA256SUMS` is missing (both are required in a `.glotml`); `model.onnx` does not decode as an ONNX model; or `meta.json`, `scaler.json` or `report.json` is not valid UTF-8 JSON, does not match its schema, or its feature count differs from the model's (decisions 1.90, 1.119, 1.120). A hash mismatch stays `GLT-E0902` | `ml-and-testing.md` §1.1, §1.2, §3 | Repackage the model with the SDK; never edit files in the package by hand |
| `GLT-E0908` | `ml.load` or `ml.scaler.load` called anywhere other than as the initializer of a program-level `const` or `let` (inside a function, method, lambda, event handler, branch or loop, or as a `var`/`mut`/`varip` initializer; decision 1.92) | `ml-and-testing.md` §1.2, §3 | Load the model once at program level: `const model = ml.load("...")`, and pass the `Model` to functions |

## E10xx: Errors: marketplace publishing and tests

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E1001` | Marketplace product has no `test` blocks (fewer than 3) or has a failing test | spec §14, §16; `ml-and-testing.md` §4.8 | Add at least 3 tests and fix them until they pass |
| `GLT-E1002` | Marketplace product is missing `reason` on a `trade.*` order | `data-and-trading.md` §4.2, A.1 | Add `reason` |
| `GLT-E1006` | Test exceeded the allowed time or bar count | `ml-and-testing.md` §4.7, §4.9 | Reduce the bar count or raise `timeout` (maximum 60 seconds) |
| `GLT-E1007` | `expect_snapshot` snapshot does not match or has not been approved | `ml-and-testing.md` §4.5, §4.9 | Review the difference, then run `glot snapshot accept` if it is correct |
| `GLT-E1008` | `inputs` in `run` has a wrong name, wrong type or is outside `min`/`max` | `ml-and-testing.md` §4.2, §4.9 | Fix the name and type to match the `input` declaration |
| `GLT-E1009` | Invalid `fixture.from_csv` or `.gcf` data | `ml-and-testing.md` §4.3, §4.9 | Fix the bad row (missing column, `high < low`, duplicate bar, decreasing time) |
| `GLT-E1010` | Publishing closed: the script is a near-copy of an existing `open` script | script publishing rules of the hosting service | Publish it `open` with credit, or appeal to moderation |
| `GLT-E1011` | A `library` cannot be published `protected` or `invite-only` | `script-sharing.md` §1.1 | Publish the library `open`, or keep it private |
| `GLT-E1012` | A closed version reuses a third-party file whose license requires source disclosure | `script-sharing.md` §7.2 | Publish `open`, or replace the file |
| `GLT-E1013` | Converted code published without confirming the right to share the original | `script-sharing.md` §7.3 | Confirm authorship or the original license |
| `GLT-E1014` | Package exceeds the hosted run limits (CPU, memory, size) | `script-sharing.md` §4.3 | Reduce `cost` (bars, series, memory) |
| `GLT-E1015` | A marketplace product loads a model with no usable validation report: a bare `.onnx`, a `.glotml` without `report.json`, or a `report.json` with an empty `train_range` or `oos_range`, `samples_oos = 0` or `leakage_check = false` (decision 1.121) | `ml-and-testing.md` §1.3; spec §18 | Export the model with the SDK's validation report (out-of-sample range and leakage check) |

## E11xx: Compile errors: libraries and imports

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E1101` | Imported library not found, or no published version matches the `@` requirement | spec §11.1 | Check the name and the version requirement |
| `GLT-E1102` | Import cycle: a library imports itself directly or through other libraries | spec §11.1 | Move the shared part into a third library |
| `GLT-E1103` | Name not exported by the imported library | spec §11.1 | Use a name the library marks `export` |
| `GLT-E1104` | Import alias clashes with another alias, a top-level name or a built-in namespace, or the same library is imported twice | spec §11.1 | Choose another alias with `as`; import each library once |
| `GLT-E1105` | No single version of a library satisfies every requirement in the build | spec §11.1 | Align the `@` requirements, or update the library that needs the older version |
| `GLT-E1106` | A `library` holds `input`, `risk`, `on_*`, `each` or top-level statements | spec §11.1 | Move them into the program that imports the library |

## E12xx: Errors: backtest

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E1201` | Missing cost profile for a symbol (backtest) | `ml-and-testing.md` §6.2, §6.9 | Declare costs, or write `costs.none` explicitly |
| `GLT-E1202` | `split` does not add up to 100% | `ml-and-testing.md` §6.3, §6.9 | Fix `in_sample` and `out_of_sample` so they total 100% |
| `GLT-E1203` | `walk_forward` exceeds the data range | `ml-and-testing.md` §6.4, §6.9 | Reduce `windows`, `step` or `train` |
| `GLT-E1204` | `monte_carlo` has too few trades (fewer than 30) | `ml-and-testing.md` §6.9 | Run a longer backtest to get enough trades |

## E13xx: Errors: replay

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-E1301` | State hash mismatch during replay (corrupt log or different compiler version) | `ml-and-testing.md` §5.5 | Use the compiler version recorded in the log; report the error if the log is corrupt |
| `GLT-E1302` | No permission to open the session's log | `ml-and-testing.md` §5.5 | Only the session owner can open it; ask the owner to share |
| `GLT-E1303` | Invalid stop-condition expression for `replay` (contains `trade.*`, an assignment, or has the wrong type) | `ml-and-testing.md` §5.1, §5.5 | Use read-only expressions only |
| `GLT-E1304` | Log is missing data (retention period expired or deleted) | `ml-and-testing.md` §5.5 | Cannot be recovered; see the log retention period |

## W02xx-W13xx: Compile warnings (and converter warnings `W02xx`, exporter warnings `W13xx`)

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-W0201` | Converter: behavior changed relative to the source code (position reversal, `[i]` index change when moving to `on_bar`, missing spread data, `iATR`/`iMomentum` formula differs from Pine, order fill differs from the Pine model, timer under 1 second) | `compatibility.md` §6 | See the details in the conversion report |
| `GLT-W0202` | Converter: `lookahead` was changed to `off` | `compatibility.md` §6 | Accept the lower, more realistic backtest result |
| `GLT-W0203` | Converter: the source code uses broker server time; a `tz` must be chosen | `compatibility.md` §6 | Choose a time zone for `time.*` or `session(...)` |
| `GLT-W0204` | Converter: `math.random(seed)` produces a different sequence from the source code | `compatibility.md` §6 | Do not depend on specific random numbers from the source code |
| `GLT-W0205` | Converter: non-standard bars (Heikin Ashi, Renko...) in `request.security` or `ticker.heikinashi` | `compatibility.md` §1.10 | Review the result; non-standard bars are a known repaint source, so prefer standard bars |
| `GLT-W0301` | `lots(...)` used; the bot is not portable (cannot export TGS-13) | spec §9.3, §14; `data-and-trading.md` §4.3 | Use `risk_pct` or `equity_pct` |
| `GLT-W0311` | `expiry` given for a `market` order (ignored) | `data-and-trading.md` §4.8, A.1 | Remove `expiry` |
| `GLT-W0601` | `while` with no visible stop condition | spec §6, §14 | Add a stop condition or use `for` |
| `GLT-W0611` | `plotcandle`/`plotbar` violates `high >= max(open, close)` or `low <= min(open, close)` | `data-and-trading.md` §11.3, A.1 | Fix the `high` and `low` values |
| `GLT-W0612` | Too many late-drawn objects (more than 50 per 1,000 bars; a run under 1,000 bars counts as 1,000, decision 1.95) | `data-and-trading.md` §11.8, A.1 | Reduce the number of objects attached backward |
| `GLT-W0801` | Absolute `bar_index` in an order condition | `data-and-trading.md` §1.1, A.1 | Use a difference such as `bar_index - ...` |
| `GLT-W0802` | Raw broker symbol (`"XAUUSD.m"`) instead of the canonical `TG:...` symbol | `data-and-trading.md` §2.4, A.1 | Use the canonical `TG:...` symbol |
| `GLT-W0803` | `session` without `tz` in a `strategy`/`expert` | `data-and-trading.md` §3.1, A.1 | Add an explicit `tz` |
| `GLT-W0804` | `account.mode` appears in an order condition | `data-and-trading.md` §6.5, A.1 | Remove it; code must behave identically in backtest, paper and live |
| `GLT-W0805` | `dist.pips` used with crypto, stocks or a symbol with no `pip` in the catalog; with no asset class, only when no `pip` is given (decision 1.96) | `data-and-trading.md` §7.5, A.1 | Use `dist.price` or `dist.atr` |
| `GLT-W0806` | `alert` carries an order string (code converted from Pine) | `data-and-trading.md` §10.4, A.1 | Use `trade.*` |
| `GLT-W0902` | Features in the code do not match the training-time list (`feature_spec_hash` mismatch) | `ml-and-testing.md` §1.4 | Fix the feature order and formulas to match `feature_names` |
| `GLT-W0903` | A single `predict` call costs more than 25% of the step limit of the resource level the run uses (level 3 for local runs and for `glot check` without a level; decision 1.89) | `ml-and-testing.md` §1.6 | Use a smaller model or call it less often |
| `GLT-W1101` | Portability score below 80 | spec §14, §19 | See the list of fixes in the portability score report |
| `GLT-W1205` | Number of parameter trials is large relative to the number of trades (prone to overfitting) | `ml-and-testing.md` §6.9 | Reduce the number of parameters tried or add data |
| `GLT-W1301` | Exporter: exported code behaves differently from Glot (level `approx`); details in the export report | `export.md` §4.2 | Compare a backtest on the target with the Glot run |
| `GLT-W1302` | Exporter: close to a soft limit of the target (Pine request calls, loop time, `max_bars_back`, compile size); for history depth, a literal index or `history` cap of 4,000 or more (decision 1.116) | `export.md` §4.2 | Test on the target; simplify if it fails |
| `GLT-W1303` | Exporter: MQL code reads another timeframe or symbol whose history must be loaded in the terminal | `export.md` §4.2 | Load that history before running |
| `GLT-W1304` | Exporter: `reason` truncated to the 31-character MQL order comment | `export.md` §4.2 | Shorten `reason` |

## R02xx-R05xx: Run time: data, account, events

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-R0201` | `SYMBOL_UNAVAILABLE` / `AMBIGUOUS`: the symbol is not at the broker, or there are several indistinguishable candidates; in a backtest, also a `universe` symbol with no bars in the run's data range (decision 1.79) | `data-and-trading.md` §2.4, A.2 | Check with `data.available(s)`; choose another symbol |
| `GLT-R0202` | `SERIES_LIMIT`: exceeded the `data.series` count at run time | `data-and-trading.md` §2.5, A.2 | Reduce the number of symbols or timeframes |
| `GLT-R0203` | `INTRABAR_LIMIT`: the `data.intrabar` array is too large | `data-and-trading.md` §2.2, A.2 | Use a larger lower timeframe |
| `GLT-R0301` | `ACCOUNT_TYPE_MISMATCH`: the declared `netting`/`hedging` differs from the real account | `data-and-trading.md` §4.11, A.2 | Fix the `account` declaration to match the account type |
| `GLT-R0401` | `NO_FX_RATE`: no reference rate available for currency conversion | `data-and-trading.md` §6.3, A.2 | Use an available currency pair; check the rate source |
| `GLT-R0501` | `EVENT_QUEUE_OVERFLOW`: `on_tick` is too slow, ticks were dropped | `data-and-trading.md` §9.3, A.2 | Reduce the work in `on_tick` |
| `GLT-R0502` | `CATCH_UP`: catching up after a restart, orders temporarily blocked | `data-and-trading.md` §9.5, A.2 | Wait for the catch-up phase to end |

## R10xx: Run time: risk gate

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-R1001` | `KILL_SWITCH`: the kill switch or a pause is active | `data-and-trading.md` §8.3, §8.4, A.2 | Re-enable via `resume` or in the app |
| `GLT-R1002` | `TRADING_HOURS`: outside trading hours | `data-and-trading.md` §8.1, A.2 | Place orders within `trading_hours` |
| `GLT-R1003` | `NEWS_BLOCK`: inside a news window | `data-and-trading.md` §8.1, A.2 | Wait for the news window to end |
| `GLT-R1004` | `COOLDOWN`: resting after a losing trade | `data-and-trading.md` §8.1, A.2 | Wait for `cooldown_after_loss` to end |
| `GLT-R1005` | `CONSECUTIVE_LOSSES`: too many consecutive losses | `data-and-trading.md` §8.1, A.2 | Wait for `resume` or for the user to re-enable |
| `GLT-R1006` | `MAX_TRADES_PER_DAY`: too many trades opened per day | `data-and-trading.md` §8.1, A.2 | Wait for the next day |
| `GLT-R1007` | `MAX_SPREAD`: spread too wide or no spread data | `data-and-trading.md` §8.1, A.2 | Wait for the spread to narrow |
| `GLT-R1008` | `MAX_OPEN_POSITIONS`: too many open positions | `data-and-trading.md` §8.1, A.2 | Close some positions |
| `GLT-R1009` | `MAX_POSITIONS_PER_SYMBOL`: too many positions per symbol | `data-and-trading.md` §8.1, A.2 | Close some positions on the symbol |
| `GLT-R1010` | `MAX_PORTFOLIO_RISK`: portfolio risk too high (including the new order) | `data-and-trading.md` §8.1, A.2 | Reduce the size or close some positions |
| `GLT-R1011` | `MAX_DAILY_LOSS`: daily loss limit exceeded | `data-and-trading.md` §8.1, A.2 | Wait for the next day or `resume` |
| `GLT-R1012` | `MAX_WEEKLY_LOSS`: weekly loss limit exceeded | `data-and-trading.md` §8.1, A.2 | Wait for the next week or `resume` |
| `GLT-R1013` | `MAX_DRAWDOWN`: drawdown limit exceeded | `data-and-trading.md` §8.1, A.2 | The user reviews the bot, then re-enables it |
| `GLT-R1014` | `SLIPPAGE_EXCEEDED`: fill price deviated by more than `max_slippage` | `data-and-trading.md` §4.12, A.2 | Loosen `max_slippage` reasonably, or place orders in calm markets |
| `GLT-R1015` | `INSUFFICIENT_MARGIN`: not enough margin for the rounded quantity | `data-and-trading.md` §4.10, A.2 | Reduce the quantity or add margin at the broker |

## R21xx and R20xx: Run time: order parameters (rounding, price, expiry)

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-R2001` | Reserved, unused (the "generic bad parameter" group) | `data-and-trading.md` A.2 | Not applicable |
| `GLT-R2002` | `DUPLICATE_ID`: the `id` is already used by an existing position or pending order | `data-and-trading.md` §4.11, A.2 | Change the `id`, or use `trade.modify` |
| `GLT-R2003` | `UNKNOWN_TARGET`: the `id` or `order_id` does not exist, or is already fully filled or closed | `data-and-trading.md` §4.13, §4.15, A.2 | Check the `id` in `positions` or `orders` |
| `GLT-R2101` | `QTY_BELOW_MIN`: the quantity after rounding is below `min_qty` | `data-and-trading.md` §4.10, A.2 | Increase capital, widen the SL or increase `risk_pct` |
| `GLT-R2102` | `QTY_ABOVE_MAX`: exceeds `max_qty` or `max_qty_total` | `data-and-trading.md` §4.10, A.2 | Use `oversize = cap` or `split`, or reduce the quantity |
| `GLT-R2103` | Reserved, unused | `data-and-trading.md` A.2 | Not applicable |
| `GLT-R2104` | `SL_NA`: `risk_pct` used but `sl` is `na` at run time | `data-and-trading.md` §4.3, A.2 | Make sure there are enough bars to compute `sl` |
| `GLT-R2105` | `STOPS_LEVEL`: SL, TP or order price too close to the price (below `stops_level`), or a modify or cancel of an order inside `freeze_level` (decision 1.126) | `data-and-trading.md` §4.4, §4.13, §4.15, A.2 | Place it farther from the price |
| `GLT-R2106` | `PRICE_SIDE`: pending order price on the wrong side of the market, or SL, TP on the wrong side | `data-and-trading.md` §4.2, §4.4, A.2 | Change the order type or fix the price level |
| `GLT-R2107` | `NOT_TRADABLE`: the symbol is `disabled`, `close_only`, or the market is closed | `data-and-trading.md` §2.4, A.2 | Wait for the market to open or choose another symbol |
| `GLT-R2108` | `REDUCE_ONLY_NO_POSITION`: `reduce_only` with no position to reduce | `data-and-trading.md` §4.11, A.2 | Remove `reduce_only` or check the position first |
| `GLT-R2109` | `EXPIRY_PAST`: `expiry` is in the past | `data-and-trading.md` §4.8, A.2 | Set `expiry` in the future |
| `GLT-R2110` | `NA_INPUT`: a required parameter is `na` at run time | `data-and-trading.md` A.2 | Check for `na` before calling |
| `GLT-R2111` | `MODIFY_FIELD`: `trade.modify` changes a parameter that cannot change for this target (for example `price` of an open position, `size` of a partly filled order) | `data-and-trading.md` §4.13, A.2 | Cancel and place a new order, or close part of the position |

## R30xx: Run time: broker and platform

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-R3001` | `BROKER_REJECT`: the broker rejected the order (broker code in `detail.broker_code`) | `data-and-trading.md` §8.3, A.2 | See `detail.broker_code` |
| `GLT-R3002` | `REQUOTE`: the price changed, the order was asked to be requoted | `data-and-trading.md` A.2 | Place it again on the next bar or tick |
| `GLT-R3003` | `TIMEOUT`: the broker did not respond in time | `data-and-trading.md` A.2 | Check the order status before placing it again |
| `GLT-R3004` | `MODE_BLOCKED` / `AI_FORBIDDEN` / `OUTSIDE_MANDATE`: `live` mode is not enabled or not confirmed, or the call came from AI or MCP, or an agent order is outside the user's mandate | `data-and-trading.md` §8.3, §12.2, A.2 | The user enables and confirms `live` in the app; AI cannot call it |
| `GLT-R3005` | `PLATFORM_LIMIT`: platform or broker limit | `data-and-trading.md` §8.6, A.2 | Cannot be turned off; see the account limits |

## C01xx-C04xx: Pine/MQL converter: codes that cannot be converted

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-C0101` | Function or variable with no equivalent in Glot 0.3 | `compatibility.md` §6 | Drop the line if it only serves display, or rewrite it with the native Glot API |
| `GLT-C0102` | Fundamental, economic, dividend, earnings or split data (outside the price chart) | `compatibility.md` §6 | Turn it into a user-entered `input`, or wait for a matching `TG:...` source |
| `GLT-C0103` | Non-standard charts (Renko, Kagi, Line Break, Point and Figure) | `compatibility.md` §6 | Use standard candles, or build the blocks from candles in Glot code |
| `GLT-C0201` | Pine version too old (v3 or below) | `compatibility.md` §6 | Upgrade to v5 in TradingView and convert again |
| `GLT-C0301` | UI event (`OnChartEvent`) | `compatibility.md` §6 | Turn the interaction into an `input` |
| `GLT-C0302` | File I/O, network calls, database | `compatibility.md` §6 | Bring data in through `data.*` or a `.glotpkg` package |
| `GLT-C0303` | DLL and external binary code (`#import`) | `compatibility.md` §6 | Rewrite that part in Glot |
| `GLT-C0304` | Custom indicator without source code (`iCustom` with `.ex4`, `.ex5`) | `compatibility.md` §6 | Provide the source code, or use the equivalent indicator in `ta` |
| `GLT-C0305` | Global variables shared between programs | `compatibility.md` §6 | Merge the programs; if used only inside one program, change to `var` |
| `GLT-C0306` | Waiting and system clocks (`Sleep`, `GetTickCount`, `TimeLocal`) | `compatibility.md` §6 | Use `on_timer`, `time`, `timenow` |
| `GLT-C0307` | Function pointers, macros, `typedef` | `compatibility.md` §6 | Write as `fn` or `interface` |
| `GLT-C0308` | Complex class structures (`dynamic_cast`, the `CExpert` framework, multi-level abstract classes) | `compatibility.md` §6 | Keep one `class` with an `interface`; write the rest by hand |
| `GLT-C0309` | Deep order book, bulk ticks | `compatibility.md` §6 | Use bars of the smallest available timeframe |
| `GLT-C0310` | On-chart UI controls (`OBJ_BUTTON`, `OBJ_EDIT`) | `compatibility.md` §6 | Turn them into `input` |
| `GLT-C0311` | Chart control and communication between programs | `compatibility.md` §6 | Remove; configure the timeframe and code in the package |
| `GLT-C0312` | Order operations out of scope (`OrderCloseBy`, orders of another EA) | `compatibility.md` §6 | Close the two positions with `trade.close` |
| `GLT-C0401` | Pine or MT strategy feature that is not available (`oca_name`, `close_entries_rule`, `calc_on_order_fills`, `OnTester`...) | `compatibility.md` §6 | Rewrite following `compatibility.md`; a feature request may be filed |
| `GLT-C0402` | One-shot script (`OnStart`) | `compatibility.md` §6 | Convert to an `expert` with `on_init`, or use an external tool |
| `GLT-C0403` | Unsupported source language (EasyLanguage, NinjaScript, cBot) | `compatibility.md` §6 | Convert by hand or have AI rewrite it; the code still passes tests and review |

## X01xx-X04xx: Glot to Pine/MQL exporter: constructs that cannot be exported

| Code | Meaning | Defined in | Suggested fix |
| --- | --- | --- | --- |
| `GLT-X0101` | Pine: dynamic dispatch on an `interface` with several implementations | `export.md` §4.1 | Use an `enum` and `match`, or export to MQL5 |
| `GLT-X0102` | Pine: lambda that cannot be inlined | `export.md` §4.1 | Use a named `fn` |
| `GLT-X0103` | Pine: recursive function | `export.md` §4.1 | Rewrite with a loop |
| `GLT-X0201` | Pine: `expert` with `on_tick`, `on_timer`, `on_trade` or several `on_bar` blocks | `export.md` §4.1 | Use one `on_bar` of the chart timeframe, or export to MQL5 |
| `GLT-X0202` | Pine: `account = hedging` | `export.md` §4.1 | Use `netting`, or export to MQL |
| `GLT-X0203` | Pine: `trade.*` on a symbol other than the chart symbol | `export.md` §4.1 | One script per symbol, or export to MQL5 |
| `GLT-X0204` | Pine: `each` with `align = skip` or `na` | `export.md` §4.1 | Use `align = fill_forward` |
| `GLT-X0205` | Pine: tick data (`t.bid`, `t.ask`, `data.tick`) | `export.md` §4.1 | Use `close`, or export to MQL5 |
| `GLT-X0206` | `symbol_info()` field with no equivalent in the target | `export.md` §4.1 | Turn it into an `input` |
| `GLT-X0301` | Pine, MQL4: Glot ML model (`ml.load`) | `export.md` §4.1 | Export to MQL5, or remove the model |
| `GLT-X0401` | Imported library license forbids redistribution | `export.md` §4.1 | Ask the author or replace the library |
| `GLT-X0402` | No source to export (marketplace `.glotpkg`, package-only library) | `export.md` §4.1 | Export only code you own as source |
| `GLT-X0403` | Source does not compile | `export.md` §4.1 | Fix the `GLT-E` errors first |
| `GLT-X0404` | Pine: a hard target limit is exceeded | `export.md` §4.1 | Split the script or reduce outputs |


Total: 158 codes.
