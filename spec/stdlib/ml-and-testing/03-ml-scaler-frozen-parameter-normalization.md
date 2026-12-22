# Glot 1.0 standard library: machine learning, testing, replay, logging, backtest: 3. `ml.scaler`: frozen-parameter normalization

Part of [ml-and-testing.md](../ml-and-testing.md) (index, conventions and contents).

## 3. `ml.scaler`: frozen-parameter normalization

Parameters are computed by the SDK on the **training set**, written to `scaler.json`, and included in the package hash. They are never recomputed on run-time data (this avoids leakage and avoids results that change with the start time).

```
fn ml.scaler.load(path: string) -> Scaler            // same constraints as ml.load, including program level only (GLT-E0908)
Model.scaler -> Scaler?                              // present when the package includes scaler.json
fn Scaler.transform(x: array<float>) -> array<float>
fn Scaler.inverse(x: array<float>) -> array<float>
Scaler.params -> ScalerParams
```

```
struct ScalerParams {
    kind: string                 // "standard" | "minmax" | "robust"
    names: array<string>
    center: array<float>         // mean | min | median
    scale: array<float>          // std | (max - min) | iqr
    clip: array<float>?          // [lo, hi] after normalization, optional
}
```

| `kind` | `transform` for each element `i` |
| --- | --- |
| `standard` | `(x[i] - mean[i]) / std[i]` |
| `minmax` | `(x[i] - min[i]) / (max[i] - min[i])` |
| `robust` | `(x[i] - median[i]) / iqr[i]` |

- `scale[i] = 0` is written as `1` at export (by the SDK), so there is no division by zero at run time.
- With `clip`, the result is clamped to `[lo, hi]` after normalization.
- `na` in gives `na` out.
- `inverse` reverses `transform` (it does not reverse `clip`).
- Length of `x` different from `names.size()`: `GLT-E0904`.
- `scaler.json` that is not valid UTF-8 JSON, does not match `ScalerParams` (unknown `kind`, `center`, `scale` or `clip` of the wrong length, a value that is not a finite number), or has a `names` count different from the model's feature count: `GLT-E0907` at compile time and at load (decision 1.90).

---
