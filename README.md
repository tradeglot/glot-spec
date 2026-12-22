<!-- tradeglot:header -->
<div align="center">

# Glot Language Specification

**The specification and grammar of the Glot language for trading indicators, strategies and automated trading programs.**

[![Status](https://img.shields.io/badge/version-1.0-0b1f3a)](#status)
[![License](https://img.shields.io/badge/license-CC%20BY%204.0-blue)](LICENSE)
[![Part of TradeGlot](https://img.shields.io/badge/part%20of-TradeGlot-0b1f3a)](https://github.com/tradeglot)

[All repositories](https://github.com/tradeglot) · [tradeglot.com](https://tradeglot.com)

</div>
<!-- /tradeglot:header -->

<a id="status"></a>

**Glot 1.0.** The grammar, the standard library, names, behavior and error codes are stable. A reference implementation runs in [Glot Studio (Beta)](https://studio-preview.tradeglot.com/) and passes the public TGS-1 conformance suite in [TradeGlot Standards](https://github.com/tradeglot/tgs). The language is released; the tools around it are still in beta and do not serve every part of the text yet.

Glot is a programming language for trading indicators, strategies and automated trading programs, by [TradeGlot](https://tradeglot.com). It is designed to:

- hold both the bar-by-bar model of Pine Script and the event-driven model of MQL5 and MQL4 in one language;
- give the same numbers everywhere: deterministic on server, browser, desktop and phone;
- be hard to write wrong: no look-ahead in strategies, unit-typed prices, distances and money, fixed-point order math;
- make one strategy run on every broker: risk-based position size, distance-based stop loss and take profit;
- be easy for people and AI to read and write: few keywords, explicit types, an error code and a suggested fix for every error;
- be honest about backtests: out-of-sample validation by default and exact replay of every order.

Trading involves risk. Glot is a tool for writing and testing trading logic; it makes no promise of profit, and past or simulated results do not guarantee future results.

## A first look

```glot
glot 1.0

indicator "Double EMA" (overlay = true)

input fast = 12 (title = "Fast EMA", min = 1)
input slow = 26 (title = "Slow EMA", min = 1)

plot(ta.ema(close, fast), "Fast")
plot(ta.ema(close, slow), "Slow")
```

## Contents

| Document | What it covers |
| --- | --- |
| [spec/glot-spec-1.0.md](spec/glot-spec-1.0.md) | The language: lexicon, the four program kinds, types and units, variable lifetime, stateful functions, data, orders, fill model, risk gate, events, machine learning, determinism, resource limits, error codes, testing, replay, honest backtesting, portability score |
| [spec/grammar.ebnf](spec/grammar.ebnf) | The EBNF grammar |
| [spec/stdlib/README.md](spec/stdlib/README.md) | The standard library: `ta`, core, data and trading, machine learning and testing; the error-code registry and the decision log |
| [spec/stdlib/compatibility.md](spec/stdlib/compatibility.md) | Conversion tables from Pine Script v4 to v6, MQL5 and MQL4 to Glot |
| [spec/stdlib/export.md](spec/stdlib/export.md) | The reverse direction: exporting Glot to Pine Script v6, MQL5 and MQL4 |
| [spec/reference/](spec/reference/README.md) | Machine-readable language reference (`glot-reference.json`), generated from the documents above; browsable at [tradeglot.com/docs/reference](https://tradeglot.com/docs/reference/) |
| [spec/conversion-examples.md](spec/conversion-examples.md) | Five worked conversions from Pine Script and MQL |
| [CHANGELOG.md](CHANGELOG.md) | What changed in each version |

## Compatibility

- Every 1.x version only adds. A program that is valid in 1.0 stays valid and keeps its meaning; a change that breaks this is Glot 2.0.
- A text that contradicts itself is corrected through a recorded decision and a changelog line.
- 26 comparisons with Pine Script and MetaTrader 5 are still to be made. They can change a conversion table or add an option, never the Glot rule. Four numbers for live trading and hosted alerts are provisional. Both are listed in the [decision log](spec/stdlib/decisions.md) (decision 1.130).
- `glot 0.3` and `glot 0.2` files keep working with the same meaning.

## How this repository works

- **Built in public.** Every change to the language is a public commit; versions are tagged (`1.0`; before it `1.0-rc1` and `0.3-draft`) with release notes. History is never squashed or rewritten.
- **Proposals in the open.** Language changes start as issues and, when needed, RFCs in [`rfcs/`](rfcs/README.md). The language team decides and records each decision here. See [CONTRIBUTING.md](CONTRIBUTING.md).
- **Checks.** Every ```` ```glot ```` example is parsed against the grammar on every pull request (`scripts/check_grammar.py`), and every link is checked (`scripts/check_links.py`).

## License and trademarks

- The specification text, grammar and examples are licensed under [CC BY 4.0](LICENSE): you may share and adapt them, including commercially, with attribution. The helper scripts in `scripts/` are licensed under Apache 2.0. See [NOTICE](NOTICE).
- "Glot" and "TradeGlot" are trademarks of TradeGlot. The license does not grant them; see [TRADEMARKS.md](TRADEMARKS.md).
- Contributions require a signed [Contributor License Agreement](CLA.md).

TradingView and Pine Script are trademarks of TradingView, Inc. MetaTrader, MQL4 and MQL5 are trademarks of MetaQuotes Ltd. TradeGlot is not affiliated with, endorsed by or sponsored by these companies; they are named only to describe compatibility.

<!-- tradeglot:footer -->
## Part of the Glot language project

Glot is the trading language of [TradeGlot](https://tradeglot.com), the platform that connects traders' accounts, code and AI tools in one place. Glot brings Pine Script and MQL ideas into one deterministic, AI-friendly language; try it in [Glot Studio (Beta)](https://studio-preview.tradeglot.com/). Each repository states its own version and status.

<details>
<summary>All open repositories</summary>

| Area | Repository | What it is |
| --- | --- | --- |
| Language and standards | **glot-spec** (this repository) | The language specification and grammar |
|  | [tgs](https://github.com/tradeglot/tgs) | TradeGlot Standards and conformance suites |
| Formats and protocols | [glot-engine-protocol](https://github.com/tradeglot/glot-engine-protocol) | Front end to engine protocol and TypeScript client |
|  | [glot-report-schema](https://github.com/tradeglot/glot-report-schema) | Backtest report format and validator |
|  | [glot-candle-format](https://github.com/tradeglot/glot-candle-format) | Market data format and Python library |
| Building blocks | [glot-charts](https://github.com/tradeglot/glot-charts) | Financial chart library for the web |
|  | [glot-extension-api](https://github.com/tradeglot/glot-extension-api) | API for Glot Studio extensions |
|  | [glot-extension-samples](https://github.com/tradeglot/glot-extension-samples) | Sample extensions |
|  | [glot-studio](https://github.com/tradeglot/glot-studio) | Open web IDE for Glot |
|  | [glot-sdk](https://github.com/tradeglot/glot-sdk) | TypeScript, Python and Go SDKs |
| AI and learning | [glot-mcp](https://github.com/tradeglot/glot-mcp) | MCP server interface for AI assistants |
|  | [mcp-hub](https://github.com/tradeglot/mcp-hub) | Hosted TradeGlot MCP server: setup and tools |
|  | [glot-skills](https://github.com/tradeglot/glot-skills) | Agent Skills for writing Glot |
|  | [glot-examples](https://github.com/tradeglot/glot-examples) | Sample indicators and strategies |
|  | [vscode-glot](https://github.com/tradeglot/vscode-glot) | VS Code extension |

</details>
<!-- /tradeglot:footer -->
