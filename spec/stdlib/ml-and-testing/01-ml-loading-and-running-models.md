# Glot 0.3 standard library: machine learning, testing, replay, logging, backtest: 1. `ml`: loading and running models

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 1. `ml`: loading and running models

### 1.1 Model package

A model is trained outside Glot and packaged as a `.glotml` file (a compressed folder) inside the bot's `.glotpkg`:

| Component | Content | Required |
| --- | --- | --- |
| `model.onnx` | ONNX model, only operators on the allowed list (spec §10) | Yes |
| `meta.json` | Name, version, training date, timeframe, feature names, class names, feature hash | Yes |
| `scaler.json` | Frozen normalization parameters (§3) | When the model was trained on normalized data |
| `report.json` | Validation report (§1.3) | Yes for marketplace products |
| `SHA256SUMS` | SHA-256 hash of each file above | Yes |

The hash of the `.glotml` is recorded in the `.glotpkg` manifest. Run contract = source code + model (by hash) + compiler version.

**Archive format (decision 1.119).** A `.glotml` is a ZIP archive (the .ZIP File Format Specification, `APPNOTE.TXT`), read through its central directory:

- **Entries.** Only the five names in the table above, each at most once, at the top level, spelled exactly (case-sensitive ASCII). No folders, no directory entries, no other files. `model.onnx`, `meta.json` and `SHA256SUMS` must be present; `scaler.json` and `report.json` are optional in the package (`report.json` is required to list the model on the marketplace, §1.3). Entry order, timestamps, comments and file-mode bits are ignored by readers; every entry is read as a regular file.
- **Compression.** Each entry is stored (method 0) or deflated (method 8). No other method, no encryption, no ZIP64 records, no split or spanned archives.
- **Integrity.** Each entry's inflated length must equal the uncompressed size in its central directory record, and its CRC-32 must match; a reader checks the declared size against the caps below **before** inflating and stops inflating at the cap.
- **Size caps** (1 MB = 1,048,576 bytes). `model.onnx` at most 50 MB uncompressed (`GLT-E0903`); `meta.json`, `scaler.json` and `report.json` at most 1 MB each; `SHA256SUMS` at most 4 KB; the `.glotml` file itself at most 54 MB (`GLT-E0903`, checked before it is opened).
- **`SHA256SUMS`.** UTF-8 text without a byte-order mark: one line per other entry present in the archive, sorted by name in byte order, each line 64 lowercase hex digits, two spaces, the entry name and `LF`. Every other entry is listed exactly once and nothing else is listed.
- **Errors.** An entry whose bytes do not match its `SHA256SUMS` line is `GLT-E0902`. Anything else above (not a ZIP archive, a missing required entry, an extra or duplicate entry, a path with `/`, `\` or `..`, another compression method, a size or CRC-32 mismatch, an entry over its cap other than `model.onnx`, a malformed `SHA256SUMS`) is `GLT-E0907`.
- **Writers** (the SDK, §1.4) write the entries in the order of the table, deflated, with the timestamp 1980-01-01 00:00 and no comments, so that the same files give the same archive bytes and the same hash.

### 1.2 Loading a model

```
fn ml.load(path: string, allow_na: bool = true, scaler: bool = true) -> Model
   [callable only as the initializer of a program-level const or let (decision 1.92)]
```

**Where `ml.load` may be called (decision 1.92).** Only as the whole initializer of a program-level `const` (preferred) or program-level `let`: outside every function, method, lambda, event handler (`on_bar`, `on_tick`, `on_trade`, `on_timer`, `on_init`, ...), branch and loop. The model is resolved from the package at compile time, so a program-level `let` holds the same model on every bar. Any other call site, including `var`, `mut` and `varip` initializers, is compile error `GLT-E0908`. The same rule applies to `ml.scaler.load` (§3).

```glot
const model = ml.load("gold_breakout.glotml")    // allowed
let backup = ml.load("gold_breakout_v2.glotml")   // allowed: program level
// inside a fn, method, lambda, on_* handler, branch or loop: GLT-E0908; pass the Model as a parameter instead
```

| Check | When | Error |
| --- | --- | --- |
| `path` is inside the `.glotpkg` (no absolute path, no `..`, no URL) | Compile | `GLT-E0501` |
| `ml.load` is the initializer of a program-level `const` or `let` | Compile | `GLT-E0908` |
| The archive follows the format above (decision 1.119); `meta.json` and `SHA256SUMS` are present (decision 1.120) | Compile and every load | `GLT-E0907` |
| Every file listed in `SHA256SUMS` matches its hash; `model.onnx` matches the manifest | Compile and every load | `GLT-E0902` |
| `model.onnx` decodes as an ONNX model; `meta.json`, `scaler.json` and `report.json` (when present) are valid UTF-8 JSON that match their schema; `scaler.json` `names` has as many entries as the model's feature count | Compile and every load | `GLT-E0907` |
| Every operator is on the allowed list (spec §10) | Compile (packaging) | `GLT-E0901` |
| `model.onnx` ≤ 50 MB uncompressed; the `.glotml` file ≤ 54 MB | Compile | `GLT-E0903` |
| Float tensors are `float32` or `float64`; `int32`/`int64` tensors only as shapes, axes and indices (§1.7) and as the label output of `TreeEnsembleClassifier` | Compile | `GLT-E0901` |
| No random operators (`RandomNormal`, `RandomUniform`, `RandomNormalLike`, `RandomUniformLike`, `Multinomial`, `Bernoulli`, `Dropout` in training mode) | Compile | `GLT-E0901` |
| Fits in the program package's memory (spec §13) | Load | `GLT-E0401` |

`path` is either a full `.glotml` package (as in the table above) or a bare `.onnx` file as in the example in spec §10 (no `meta.json`, `scaler.json`, or `report.json`: `Model.metadata` is empty and it cannot be listed on the marketplace). `ml.load` does not read disk at run time: the model is already in the package. This preserves the "no file reads or writes" rule of spec §12.

### 1.3 The `Model` type

```
fn Model.predict(x: array<float>) -> array<float>
fn Model.predict(x: matrix<float>) -> array<float>
   [deterministic] [cost: §1.6]
```

| Input | Meaning | Result |
| --- | --- | --- |
| `array<float>` of length `F` | One sample of `F` features (matches `input_shape`) | Array of length `O` (the model's output count) |
| `matrix<float>` of shape `R x F` | `R` samples (or `R` time steps for `LSTM`/`GRU`) | Flat row-major array of length `R * O`; for sequence models, length `O` |

- `na` in the input: `predict` does not raise an error; it returns an array of all `na` (same length), so `p > 0.62` evaluates to `false`. To catch it as an error, set `allow_na = false` (§1.5).
- Wrong shape (length other than `F`): run-time error `GLT-E0904`.
- `LSTM`/`GRU` keep no state between calls: each call starts from a zero hidden state. The developer builds the `R x F` window from the series.
- Accumulation runs in a fixed order in the runtime, so server, browser, desktop, and phone produce the same prediction bit for bit.

```
fn Model.predict_batch(x: matrix<float>) -> matrix<float>
   [like predict but returns an R x O matrix; for non-sequence models]
```

```
fn Model.predict_proba(x: array<float> | matrix<float>) -> array<float>
   [classification models only; returns per-class probabilities summing to 1 within 1e-6]
```

| Model type | `predict` | `predict_proba` |
| --- | --- | --- |
| Binary classification, output is the class-1 probability | `[p1]` | `[1 - p1, p1]` |
| Multi-class classification (Softmax, `TreeEnsembleClassifier`) | Per-class probabilities | Same as `predict` |
| Regression (`TreeEnsembleRegressor`, real-valued output) | Predicted value | Error `GLT-E0904` |

Class order comes from `metadata.classes`.

**Tree classifiers (decision 1.87).** `TreeEnsembleClassifier` has two outputs: the `int64` label and the probabilities. The label output is allowed and ignored: `predict` and `predict_proba` read only the probabilities. A binary tree classifier whose probability output has one column `p` (the class-1 probability) gives `predict = [p]` and `predict_proba = [1 - p, p]`; one with two columns gives both as they are, after the sum check. The same `[1 - p, p]` rule applies to any binary model with a single sigmoid output.

```
Model.input_shape  -> array<int>     // e.g. [3] or [30, 8] (steps x features); batch axis not counted; dynamic sizes are -1
Model.output_shape -> array<int>     // e.g. [1] or [3]; a leading batch axis of size 1 is dropped
Model.metadata     -> ModelMeta
```

**Batch axis (decision 1.91).** The batch axis is axis 0 of the model's first input. For a model whose first operator on that input is `LSTM` or `GRU` with the ONNX default `layout = 0` (`[steps, batch, features]`), the batch axis is axis 1; with `layout = 1` it is axis 0. `input_shape` lists the input's axes without the batch axis, in order, and shows a dynamic size (a symbolic or missing dimension) as `-1`; `predict` fills the batch axis itself (1 for an `array`, `R` for `predict_batch`). `output_shape` is the first output's shape with a leading batch axis of size 1 (or a dynamic one) dropped; for `TreeEnsembleClassifier` the first output read is the probability output. Shape checks against `input_shape` treat `-1` as any length of at least 1.

```
struct ModelMeta {
    name: string
    version: string               // "1.4.0"
    trained_at: time              // training date, UTC
    framework: string             // "lightgbm", "xgboost", "pytorch" (informational, does not affect running)
    feature_names: array<string>  // feature order at training time
    feature_spec_hash: string     // hash of the normalized feature list (§2.9)
    classes: array<string>        // empty for regression
    timeframe: timeframe?         // training timeframe
    sha256: string
    validation: ValidationReport
}

struct ValidationReport {
    train_range: array<time>      // [from, to]
    oos_range: array<time>        // out-of-sample range, does not overlap train_range
    samples_train: int
    samples_oos: int
    metrics: map<string, float>   // e.g. "auc_oos": 0.57, "accuracy_oos": 0.54, "logloss_oos": 0.69
    leakage_check: bool           // the SDK ran the leakage check (§2.10) and it passed
    notes: string
}
```

`metadata` is readable at run time and does not change per bar. `validation` is read from `report.json`; without it every field is empty. The marketplace shows `validation` on the product page; a product missing `oos_range` or with `leakage_check = false` cannot be listed (consistent with spec §18).

**Marketplace check for a model (decision 1.121).** Publishing a product that loads a model runs the checks of §1.2 on every model it loads, then the listing checks below. Every error blocks the listing; warnings are shown on the product page.

| Finding | Code |
| --- | --- |
| The package or one of its files is unreadable or invalid (archive format, missing `meta.json` or `SHA256SUMS`, bad JSON) | `GLT-E0907` |
| A file does not match its hash | `GLT-E0902` |
| An operator or data type outside the allowed list (spec §10) | `GLT-E0901` |
| `model.onnx` over 50 MB, or the `.glotml` over 54 MB | `GLT-E0903` |
| No usable validation report: a bare `.onnx`, a `.glotml` without `report.json`, or a `report.json` with an empty `train_range` or `oos_range`, `samples_oos = 0` or `leakage_check = false` | `GLT-E1015` |
| `oos_range` overlaps or precedes `train_range` | `GLT-E0906` |
| The code's features do not match the training list | `GLT-W0902` |
| One `predict` call costs more than 25% of the step limit of the minimum resource level shown on the listing | `GLT-W0903` |

All findings are reported together, in the order of the table, not only the first one.

### 1.4 Training workflow (export/import interface only)

Glot does not train. The Python SDK `tradeglot.ml` (separate package, open license) does three things:

| Python function (proposed) | Job |
| --- | --- |
| `tradeglot.ml.features(spec)` | Computes normalized features with **the same formulas** as `ml.features` in §2, checked by the reference implementation's conformance suite |
| `tradeglot.ml.fit_scaler(X, kind)` | Computes normalization parameters on the **training set** and writes `scaler.json` |
| `tradeglot.ml.export(model, features, scaler, report)` | Exports ONNX via `skl2onnx`/`onnxmltools`/`torch.onnx` (reference tools; SDK names and exporter versions: verify in conformance, decision 2.24), checks operators, checks leakage, writes the `.glotml` and its hash |

Import convention: the `feature_names` at export must be in the exact order the Glot code passes to `predict`. `glot check` compares the count and `feature_spec_hash`; a mismatch raises warning `GLT-W0902` (features in the code do not match the training list).

### 1.5 Load options

```
const model = ml.load("gold_breakout.glotml", allow_na = true, scaler = true)
```

| Parameter | Default | Meaning |
| --- | --- | --- |
| `allow_na` | `true` | With `false`, `na` in the input is run-time error `GLT-E0904`; use it when you want the bot to stop rather than silently produce no signal |
| `scaler` | `true` if the package has `scaler.json` | `true`: `predict` automatically applies `scaler.transform` to the input before running; `false`: the user normalizes |

### 1.6 Step cost

Cost counts toward the package's step limit (spec §13) and appears in the performance report. Step-cost constants per operator and the warning at 25% of the step limit are decided (decision 3.1): a step of a model operator is priced to take about as long as a step of the rest of the program, so one step limit bounds both.

| Operator | Cost (step units; decision 3.1) |
| --- | --- |
| `MatMul`, `Gemm` | `ceil(m * k * n / 16)` |
| 1-D `Conv` | `ceil(in_channels * out_channels * kernel_size * out_length / 16)` |
| `LSTM`, `GRU` | `ceil(steps * 4 * hidden * (hidden + input) / 16)` (LSTM), factor 3 instead of 4 (GRU) |
| `TreeEnsemble*` | `tree_count * max_depth` |
| `Constant`, `Shape`, `Identity`, `Dropout` (inference), `Squeeze`, `Unsqueeze` (decision 1.86) | `0` (no element is computed; the shape subgraph is evaluated once) |
| `Transpose`, `Cast` (decision 1.86) | `output_element_count` |
| Everything else | `output_element_count` |

The compiler estimates the total cost of one `predict` call from `input_shape` (a `-1` size counts as 1) and records it in the report. A single call above 25% of the step limit of the resource level the run uses raises warning `GLT-W0903` (decision 1.89): for a hosted run, the level that runs it (spec §13); for a local run (desktop, browser) and for `glot check` without a level, level 3 (decision 1.53). Exceeding the limit: `GLT-E0401`, naming the most expensive layer.

### 1.7 Integer tensors and structural operators

Glot computes in `float32` or `float64` only. Integer tensors (`int32`, `int64`) are allowed in an ONNX model only in its *shape subgraph* (decision 1.85): an integer tensor (an initializer, a `Constant`, the output of `Shape`, or a `Cast` to an integer type) is allowed when every path from it ends at one of these inputs:

| Operator | Integer inputs |
| --- | --- |
| `Reshape` | `shape` |
| `Gather` | `indices` |
| `Slice` | `starts`, `ends`, `axes`, `steps` |
| `Squeeze`, `Unsqueeze` | `axes` |

Inside the shape subgraph, allowed operators (`Shape`, `Gather`, `Concat`, `Slice`, `Squeeze`, `Unsqueeze`, `Cast`, `Add`, `Sub`, `Mul`, `Div`, `Identity`) work on integers with ONNX semantics (`Div` truncates toward zero); the compiler evaluates the shape subgraph once from `input_shape` when it can. The `int64` label output of `TreeEnsembleClassifier` is also allowed (§1.3). An integer tensor anywhere else (an integer model input, an integer output other than that label, integer data flowing into `MatMul`, `Relu` and similar) is `GLT-E0901`.

Structural operators (decision 1.86):

| Operator | Rule |
| --- | --- |
| `Constant` | Same type rules as an initializer: float data `float32`/`float64`, integers only in the shape subgraph |
| `Shape` | Output is `int64` and belongs to the shape subgraph |
| `Transpose`, `Squeeze`, `Unsqueeze`, `Identity` | ONNX semantics |
| `Cast` | Only between allowed types: `float32` and `float64` either way, `int32` and `int64` either way, and a float to an integer type only when the result is in the shape subgraph; any other `to` type (`float16`, `bool`, `string`, ...) is `GLT-E0901` |
| `Dropout` | Allowed only in inference mode, and runs as `Identity` (the mask output, if used, is all `true`). Inference mode means no `training_mode` input, or a constant `false` one; any other `training_mode` is `GLT-E0901` |

Random operators stay forbidden.

---
