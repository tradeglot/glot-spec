# RFC NNNN: Title

- Status: Proposed | Accepted | Rejected | Postponed
- Author: GitHub user name
- Issue: link to the proposal issue
- Decision: (filled in by the language team, with the reason)

## Summary

One paragraph: what changes.

## Motivation

The problem, with a real example of Pine, MQL or Glot code that is hard to write today.

## Design

The exact change: grammar (as a diff of `spec/grammar.ebnf`), semantics, stdlib signatures, error codes. Every example must parse with the checks in `scripts/`.

## Determinism, units and safety

How the change keeps the guarantees of spec §12 (same code, same numbers everywhere), unit typing (§4.4), and the real-money rules (stdlib `data-and-trading` §12).

## Conversion

How Pine and MQL code that uses the equivalent feature converts to Glot, and how Glot exports back (`spec/stdlib/compatibility.md`, `spec/stdlib/export.md`).

## Alternatives

What else was considered and why it was not chosen.

## Unresolved questions
