# Contributing to the Glot Language Specification

The Glot language is designed in the open. This repository is the source of truth for the language: every change is a public commit, and drafts are tagged (`0.3-draft`, `0.4-draft`, ...). History is never squashed or rewritten.

## Status first

The specification is at **release candidate 1 for Glot 1.0** (`1.0-rc1`). A reference implementation runs in [Glot Studio (Beta)](https://studio-preview.tradeglot.com/) and passes the public TGS-1 conformance suite in [TradeGlot Standards](https://github.com/tradeglot/tgs); where it differs from this text, the difference is settled by a recorded decision. Before Glot 1.0 is released, a change to a syntax form, function name or error code needs a recorded decision. The grammar of 0.3 is frozen for 1.0: a grammar change needs a recorded language decision (below).

## Ways to help

| You want to | Do this |
| --- | --- |
| Ask a question or share an idea | Start a thread in [Discussions](https://github.com/tradeglot/glot-spec/discussions). |
| Find a first task | Pick an issue labeled [good first issue](https://github.com/tradeglot/glot-spec/labels/good%20first%20issue) and say in it that you are taking it. |
| Report a mistake, contradiction or unclear text | Open an issue with the "Spec problem" template. Quote the file and section. |
| Fix a typo, a broken link or an example that does not parse | Open a pull request directly. |
| Propose a language change (new syntax, new stdlib function, changed behavior) | Open an issue with the "Language proposal" template first. If the language team asks for an RFC, add a file under [`rfcs/`](rfcs/README.md) by pull request. |

## How decisions are made

1. A proposal is discussed in its issue or RFC pull request, in public.
2. The language team decides. The decision and its reason are recorded in the repository: a row in [`spec/stdlib/decisions.md`](spec/stdlib/decisions.md) for library behavior, or an accepted RFC for language changes.
3. The spec and stdlib files are updated in the same pull request as the decision.
4. Accepted decisions are not edited silently; a later change is a new decision that names the one it replaces.

## Rules for every pull request

- Sign the [CLA](CLA.md) once (the CLA check tells you how).
- Write in standard English (US spelling). Numbers use the international format (4,116.40).
- Every ```` ```glot ```` example must parse. Run the checks before you push:

  ```bash
  python3 -m venv .venv && .venv/bin/python -m pip install lark==1.3.1
  .venv/bin/python scripts/check_grammar.py
  .venv/bin/python scripts/check_links.py
  ```

- Keep one topic per pull request. Large stdlib modules are split into an index file (`spec/stdlib/<module>.md`) and section files (`spec/stdlib/<module>/NN-<name>.md`); a new section is a new file plus one line in the module index.
- Trading content: no profit promises, and every statement about performance carries the risk. Glot never lets AI place a real-money order and never puts a language model in the real-time decision loop; proposals that change this are out of scope.

## Code of conduct

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md). In short: be respectful and specific, criticize designs, not people. Maintainers may hide or lock comments that are abusive, off topic or promotional (including signal selling and profit claims).
