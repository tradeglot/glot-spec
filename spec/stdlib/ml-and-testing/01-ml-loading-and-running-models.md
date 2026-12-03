# Glot 0.2 standard library: machine learning, testing, replay, logging, backtest: 1. `ml`: loading and running models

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

### 1.2 Loading a model

```
fn ml.load(path: string, allow_na: bool = true, scaler: bool = true) -> Model
   [callable only at program level, outside every branch; declare it with const]
```

| Check | When | Error |
| --- | --- | --- |
| `path` is inside the `.glotpkg` (no absolute path, no `..`, no URL) | Compile | `GLT-E0501` |
| `model.onnx` hash matches `SHA256SUMS` and the manifest | Compile and every load | `GLT-E0902` |
| Every operator is on the allowed list (spec §10) | Compile (packaging) | `GLT-E0901` |
| File size ≤ 50 MB | Compile | `GLT-E0903` |
| Data type is `float32` or `float64` | Compile | `GLT-E0901` |
| No random operators (`RandomNormal`, `RandomUniform`, `Dropout` in training mode) | Compile | `GLT-E0901` |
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

```
Model.input_shape  -> array<int>     // e.g. [3] or [30, 8] (steps x features); batch dimension not counted
Model.output_shape -> array<int>     // e.g. [1] or [3]
Model.metadata     -> ModelMeta
```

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

`metadata` is readable at run time and does not change per bar. The marketplace shows `validation` on the product page; a product missing `oos_range` or with `leakage_check = false` cannot be listed (consistent with spec §18).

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

Cost counts toward the package's step limit (spec §13) and appears in the performance report. Step-cost constants per operator and the warning at 25% of the step limit are provisional (decision 3.1).

| Operator | Cost (step units; provisional, decision 3.1) |
| --- | --- |
| `MatMul`, `Gemm` | `ceil(m * k * n / 16)` |
| 1-D `Conv` | `ceil(in_channels * out_channels * kernel_size * out_length / 16)` |
| `LSTM`, `GRU` | `ceil(steps * 4 * hidden * (hidden + input) / 16)` (LSTM), factor 3 instead of 4 (GRU) |
| `TreeEnsemble*` | `tree_count * max_depth` |
| Everything else | `output_element_count` |

The compiler estimates the total cost of one `predict` call from `input_shape` and records it in the report. A single call above 25% of the package step limit raises warning `GLT-W0903`. Exceeding the limit: `GLT-E0401`, naming the most expensive layer.

---
