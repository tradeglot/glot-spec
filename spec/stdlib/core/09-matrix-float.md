# Glot 0.2 Core Library: Types, Operators and Utilities: 9. `matrix<float>`

Part of [core.md](../core.md) (index, conventions and contents).

## 9. `matrix<float>`

A two-dimensional matrix of real numbers, stored by row. Elements are unitless `float` (to put a `float<px>` in, use `.raw`). Indexes start at 0. Create with `matrix<float>(rows, cols)` (spec §4.5) or `matrix.new(rows, cols, init)`.

- **Limit:** `rows >= 1`, `cols >= 1`, `rows × cols ≤ 100,000` (exceeding it is `GLT-E0217`). Used by reference like `array`.
- **Dimension errors:** any operation whose dimensions do not match (adding different sizes, multiplying with wrong dimensions, inverting a non-square matrix, a row/column index out of range) is error `GLT-E0216`.
- **Deterministic:** every operation is a fixed loop in increasing index order, with a single accumulator, no FMA, no parallelism, no BLAS.
- **`na`:** an `na` element propagates: the result of an operation that touches an `na` element is `na` at that cell (for `det`, `inverse`, `solve` the whole result is `na`).

```
fn matrix.new(rows: int, cols: int, init: float = 0.0) -> matrix<float>
   [na: rows or cols < 1 → GLT-E0211; rows × cols > 100,000 → GLT-E0217]
   [reference: Pine v6 matrix.new<float> · MQL5 matrix m(rows, cols)]
fn matrix.identity(n: int) -> matrix<float>
   [reference: Pine v6 (none) · MQL5 matrix::Identity]
fn matrix.from_rows(rows: array<array<float>>) -> matrix<float>
   [na: rows of different lengths → GLT-E0216] [reference: Pine v6 matrix.add_row · MQL5 matrix::Assign]
fn matrix.get(m: matrix<float>, r: int, c: int) -> float
   [na: index out of range → GLT-E0216] [reference: Pine v6 matrix.get · MQL5 m[r][c]]
fn matrix.set(m: matrix<float>, r: int, c: int, v: float) -> void
   [na: index out of range → GLT-E0216] [reference: Pine v6 matrix.set · MQL5 m[r][c] = v]
fn matrix.rows(m: matrix<float>) -> int
   [reference: Pine v6 matrix.rows · MQL5 matrix::Rows]
fn matrix.cols(m: matrix<float>) -> int
   [reference: Pine v6 matrix.columns · MQL5 matrix::Cols]
fn matrix.add(a: matrix<float>, b: matrix<float> | float) -> matrix<float>
   [na: different sizes (when b is a matrix) → GLT-E0216] [reference: Pine v6 matrix.sum · MQL5 operator +]
fn matrix.sub(a: matrix<float>, b: matrix<float> | float) -> matrix<float>
   [na: different sizes → GLT-E0216] [reference: Pine v6 matrix.diff · MQL5 operator -]
fn matrix.mul(a: matrix<float>, b: matrix<float> | float) -> matrix<float>
   [na: a.cols ≠ b.rows → GLT-E0216] [reference: Pine v6 matrix.mult · MQL5 MatMul / operator *]
fn matrix.transpose(m: matrix<float>) -> matrix<float>
   [reference: Pine v6 matrix.transpose · MQL5 matrix::Transpose]
fn matrix.det(m: matrix<float>) -> float
   [na: not square → GLT-E0216; has an na cell → na] [reference: Pine v6 matrix.det · MQL5 matrix::Det]
fn matrix.inverse(m: matrix<float>) -> matrix<float>
   [na: not square → GLT-E0216; singular → GLT-E0211] [reference: Pine v6 matrix.inv · MQL5 matrix::Inv]
fn matrix.try_inverse(m: matrix<float>) -> matrix<float>?
   [na: singular → na; not square → GLT-E0216]
fn matrix.solve(a: matrix<float>, b: array<float>) -> array<float>
   [na: a not square or size(b) ≠ a.rows → GLT-E0216; singular → GLT-E0211] [reference: Pine v6 (none) · MQL5 matrix::Solve]
fn matrix.try_solve(a: matrix<float>, b: array<float>) -> array<float>?
   [na: singular → na]
fn matrix.row(m: matrix<float>, r: int) -> array<float>
   [na: out of range → GLT-E0216] [reference: Pine v6 matrix.row · MQL5 matrix::Row]
fn matrix.col(m: matrix<float>, c: int) -> array<float>
   [na: out of range → GLT-E0216] [reference: Pine v6 matrix.col · MQL5 matrix::Col]
fn matrix.sum(m: matrix<float>) -> float
   [reference: Pine v6 matrix.sum (is matrix addition) · MQL5 matrix::Sum]
fn matrix.avg(m: matrix<float>) -> float
   [reference: Pine v6 matrix.avg · MQL5 matrix::Mean]
```

**Fixed algorithms:**

- `mul`: `c[i][j] = Σ_k a[i][k] × b[k][j]`, three loops `i`, `j`, `k` increasing, accumulating from `0.0`.
- `det`, `inverse`, `solve`: **Doolittle LU decomposition with partial pivoting**. At step `k` choose the row `p ≥ k` with the largest `|a[p][k]|`, and **on a tie choose the row with the smallest index**; swap rows, then eliminate. `det = permutation sign × product of the diagonal of U`, multiplied in increasing `k` order. `inverse` and `solve` do forward and backward substitution for each column. No other algorithm is used.
- **Singular** when a pivot has `|u[k][k]| ≤ n × epsilon × max|a|` (`epsilon = 2.220446049250313e-16`, `max|a|` is the largest absolute element of the original matrix). An all-zero matrix is singular. In other words, a nearly singular (ill-conditioned) matrix also counts as singular; to inspect it, `det` still returns a value near 0 without reporting an error (provisional, decision 3.6).
- `sum` adds in row-then-column order; `avg = sum / (rows × cols)`.

**`eigen` (eigenvalues, eigenvectors): not in 0.2** (decision 1.33). Reasons: (1) iterative algorithms (QR, Jacobi) must stop at a convergence threshold, and each variant gives slightly different results; to be deterministic bit for bit, one variant and a number of sweeps must be pinned; (2) the sign and order of eigenvectors are not unique, so a normalization convention is needed; (3) a non-symmetric matrix has complex eigenvalues, which `matrix<float>` cannot represent; (4) the O(n³) cost over many sweeps is hard to estimate for the step limit. Plan for 0.3: `matrix.eigen_sym(m)` for symmetric matrices only, a Jacobi algorithm with a fixed-sweep schedule (at most 50 sweeps, a fixed order of `(p, q)` pairs), eigenvalues sorted in descending order, eigenvectors normalized to length 1 with the first non-zero component positive.

```glot
// Degree-1 linear regression via the normal equations: beta = (XᵀX)⁻¹ Xᵀy
let X = matrix.from_rows(rows_x)               // n × 2
let beta = X.transpose().mul(X).solve(xt_y)    // 2 elements
```

---
