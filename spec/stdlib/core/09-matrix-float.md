# Glot 1.0 Core Library: Types, Operators and Utilities: 9. `matrix<float>`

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
- **Singular** when a pivot has `|u[k][k]| ≤ 100 × n × epsilon × max|a|` (`epsilon = 2.220446049250313e-16`, `max|a|` is the largest absolute element of the original matrix; for `rank` of a rectangular matrix `n = max(rows, cols)`). An all-zero matrix is singular. In other words, a nearly singular (ill-conditioned) matrix also counts as singular; to inspect it, `det` still returns a value near 0 without reporting an error. The factor 100 absorbs the rounding left in the pivot of an exactly rank-deficient matrix, which reaches about 80 × n × epsilon × max|a| (decision 3.6).
- `sum` adds in row-then-column order; `avg = sum / (rows × cols)`.

### 9.1 Shape, copies and element order (decision 1.54)

```
fn matrix.copy(m: matrix<float>) -> matrix<float>
   [reference: Pine v6 matrix.copy · MQL5 assignment]
fn matrix.fill(m: matrix<float>, v: float, r1: int = 0, c1: int = 0, r2: int = -1, c2: int = -1) -> void
   [na: index out of range → GLT-E0216] [reference: Pine v6 matrix.fill · MQL5 matrix::Fill]
fn matrix.add_row(m: matrix<float>, at: int = -1, values: array<float> = []) -> void
fn matrix.add_col(m: matrix<float>, at: int = -1, values: array<float> = []) -> void
   [na: size(values) not 0 and not the row (column) length → GLT-E0216] [reference: Pine v6 matrix.add_row, matrix.add_col]
fn matrix.remove_row(m: matrix<float>, r: int = -1) -> array<float>
fn matrix.remove_col(m: matrix<float>, c: int = -1) -> array<float>
   [na: out of range, or the last row (column) → GLT-E0216] [reference: Pine v6 matrix.remove_row, matrix.remove_col]
fn matrix.swap_rows(m: matrix<float>, r1: int, r2: int) -> void
fn matrix.swap_cols(m: matrix<float>, c1: int, c2: int) -> void
   [reference: Pine v6 matrix.swap_rows, matrix.swap_columns · MQL5 matrix::SwapRows, SwapCols]
fn matrix.reshape(m: matrix<float>, rows: int, cols: int) -> void
   [na: rows × cols ≠ m.rows × m.cols → GLT-E0216] [reference: Pine v6 matrix.reshape · MQL5 matrix::Reshape]
fn matrix.reverse(m: matrix<float>) -> void
   [reference: Pine v6 matrix.reverse]
fn matrix.submatrix(m: matrix<float>, r1: int, r2: int, c1: int, c2: int) -> matrix<float>
   [na: empty or out of range → GLT-E0216] [reference: Pine v6 matrix.submatrix]
fn matrix.concat(a: matrix<float>, b: matrix<float>) -> void
   [na: a.cols ≠ b.cols → GLT-E0216] [reference: Pine v6 matrix.concat]
fn matrix.sort(m: matrix<float>, col: int = 0, order: string = "asc") -> void
   [reference: Pine v6 matrix.sort]
```

- `at = -1` (and `r = -1`, `c = -1`) means after the last row or column. `add_row` with empty `values` adds a row of `na`.
- `fill` with `r2 = -1` or `c2 = -1` fills to the last row or column; the range is half-open like `a..b`.
- `reshape` keeps the elements in row order and changes only the shape. `reverse` reverses the row-order sequence of all elements (the first element becomes the last).
- `submatrix` takes rows `r1..r2` and columns `c1..c2` (half-open) into a new matrix.
- `concat` appends the rows of `b` below `a`, in place.
- `sort` reorders whole rows by the values in column `col` (`order` is `"asc"` or `"desc"`, as `array.sort`); the sort is stable, and rows with `na` in that column go last.

### 9.2 Algebra and statistics (decision 1.54)

```
fn matrix.trace(m: matrix<float>) -> float
   [na: not square → GLT-E0216] [reference: Pine v6 matrix.trace · MQL5 matrix::Trace]
fn matrix.pow(m: matrix<float>, n: int) -> matrix<float>
   [na: not square → GLT-E0216; n < 0 → GLT-E0211] [reference: Pine v6 matrix.pow · MQL5 matrix::MatrixPower]
fn matrix.kron(a: matrix<float>, b: matrix<float>) -> matrix<float>
   [na: result over 100,000 elements → GLT-E0217] [reference: Pine v6 matrix.kron · MQL5 matrix::Kron]
fn matrix.rank(m: matrix<float>) -> int
   [reference: Pine v6 matrix.rank · MQL5 matrix::Rank]
fn matrix.pinv(m: matrix<float>) -> matrix<float>
   [na: rank < min(rows, cols) → GLT-E0211] [reference: Pine v6 matrix.pinv · MQL5 matrix::PInv]
fn matrix.min(m: matrix<float>) -> float
fn matrix.max(m: matrix<float>) -> float
fn matrix.median(m: matrix<float>) -> float
fn matrix.mode(m: matrix<float>) -> float
   [reference: Pine v6 matrix.min, max, median, mode · MQL5 matrix::Min, Max, Median]
fn matrix.eigen_sym(m: matrix<float>) -> EigenResult
   [na: not square, or not symmetric → GLT-E0216] [reference: Pine v6 matrix.eigenvalues, matrix.eigenvectors (symmetric input) · MQL5 matrix::EigenVals (symmetric input)]
```

`EigenResult` is a struct: `values: array<float>` (descending) and `vectors: matrix<float>` (column `j` is the eigenvector of `values[j]`).

- `pow(m, 0)` is the identity. `pow` multiplies by repeated squaring of the bits of `n` from the lowest, using `mul`.
- `kron(a, b)` has size `(a.rows × b.rows) × (a.cols × b.cols)`, cell `[i × b.rows + k][j × b.cols + l] = a[i][j] × b[k][l]`.
- `rank` runs the LU elimination of §9 and counts the pivots above the singular threshold (the same threshold as `det`, `inverse`).
- `pinv`: for `rows ≥ cols`, `(mᵀ m)⁻¹ mᵀ`; otherwise `mᵀ (m mᵀ)⁻¹`, each with `mul`, `transpose` and `inverse`. A rank-deficient matrix is rejected rather than solved with a singular value decomposition, which has no fixed bit-for-bit algorithm yet.
- `min`, `max`, `median`, `mode` skip `na` and return `na` when every cell is `na`. `median` sorts and, for an even count, averages the two middle values. `mode` returns the most frequent value, and on a tie the smallest of them.
- `eigen_sym`: cyclic Jacobi with a fixed schedule. Each sweep visits the pairs `(p, q)` with `p < q` in row order (`p` increasing, then `q` increasing) and applies one rotation per pair whose off-diagonal value is not exactly 0. It stops after the first sweep in which every off-diagonal value is at most `n × epsilon × max|a|`, or after 50 sweeps. Values are sorted in descending order (stable: equal values keep their diagonal order). Each eigenvector is scaled to length 1, with its first non-zero component positive. A matrix is symmetric when `m[i][j] == m[j][i]` exactly for every cell. This replaces the plan in decision 1.33. Non-symmetric eigenvalues can be complex, which `matrix<float>` cannot hold, so they stay out of scope.

### 9.3 Checks (decision 1.54)

```
fn matrix.is_square(m: matrix<float>) -> bool
fn matrix.is_zero(m: matrix<float>) -> bool
fn matrix.is_identity(m: matrix<float>) -> bool
fn matrix.is_binary(m: matrix<float>) -> bool
fn matrix.is_diagonal(m: matrix<float>) -> bool
fn matrix.is_antidiagonal(m: matrix<float>) -> bool
fn matrix.is_symmetric(m: matrix<float>) -> bool
fn matrix.is_antisymmetric(m: matrix<float>) -> bool
fn matrix.is_triangular(m: matrix<float>) -> bool
fn matrix.is_stochastic(m: matrix<float>) -> bool
   [reference: Pine v6 matrix.is_* (same names)]
```

- All comparisons are exact (no tolerance). Any `na` cell makes every check `false`.
- `is_diagonal`, `is_antidiagonal`, `is_symmetric`, `is_antisymmetric`, `is_triangular` (upper or lower) and `is_identity` are `false` for a matrix that is not square.
- `is_binary`: every cell is 0 or 1. `is_stochastic`: every cell is `≥ 0` and every row sums to exactly 1.0 (row sums use the order of `sum`).

```glot
// Degree-1 linear regression via the normal equations: beta = (XᵀX)⁻¹ Xᵀy
let X = matrix.from_rows(rows_x)               // n × 2
let beta = X.transpose().mul(X).solve(xt_y)    // 2 elements
```

---
