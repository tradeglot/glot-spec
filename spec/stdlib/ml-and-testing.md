# Glot 0.3 standard library: machine learning, testing, replay, logging, backtest

Status: draft for review · 2026-12-02 · Accompanies `../glot-spec-0.3.md` (§10, 11, 16, 17, 18, 19) and the signature conventions in [README.md](README.md).
Every function name, error code, and default value here may still change before Glot 1.0; a reference implementation runs in Glot Studio (Beta), and gaps it reports are decided in the decision log. Items that need numeric verification or measurement are tagged "(verify in conformance, decision 2.x)" or "(provisional, decision 3.x)" and are collected in [decisions.md](decisions.md).

Modules in this file: `ml`, `ml.features`, `ml.scaler`, `test`, `fixture`, `expect`, `replay`, `log`, `backtest`.

## General rules (read first)

1. **No LLM in the decision loop.** `ml` only runs small, deterministic ONNX models on the CPU inside the VM. No function calls the network, an LLM, or an outside service. The "why this trade" report (§5.4) is generated mechanically from the trade's dependency tree, not by an LLM.
2. **AI never places real-money orders on its own authority** (only within the level the user grants, data-and-trading §12.2). AI-written code still goes through the compiler, `test` blocks, an honest backtest, and the user's confirmation step (gold label), the same as human-written code. Nothing in this file lets you skip those steps.
3. **Limits only decide whether a program can run; they never change results** (spec §13). This applies to `ml.predict`, `log.*`, and `test` too.
4. **No look-ahead.** Every function here reads only closed bars and older bars, following the convention in `ta.md`.
5. Numbers use international format (4,116.40). Functions keep unit labels as in spec §4.4.

---

## Section files

Each section lives in its own file so agents can read one part at a time.

- [1. `ml`: loading and running models](ml-and-testing/01-ml-loading-and-running-models.md)
- [2. `ml.features`: built-in normalized features](ml-and-testing/02-ml-features-built-in-normalized.md)
- [3. `ml.scaler`: frozen-parameter normalization](ml-and-testing/03-ml-scaler-frozen-parameter-normalization.md)
- [4. `test`, `fixture`, `expect`: testing in the language](ml-and-testing/04-test-fixture-expect-testing-in.md)
- [5. `replay`: replay and trade explanation](ml-and-testing/05-replay-replay-and-trade-explanation.md)
- [6. `log` and `backtest`](ml-and-testing/06-log-and-backtest.md)
- [7. Open items](ml-and-testing/07-open-items.md)
