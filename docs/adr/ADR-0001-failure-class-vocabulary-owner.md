# ADR-0001: `FailureClass` is the constellation failure vocabulary

- Status: Accepted
- Date: 2026-12-16
- Decision owner: repository owner (operator decision recorded in the CI-constellation
  integration plan of 2026-12-16, recommendation 3: "observability-core owns the failure
  taxonomy, with Resolver and SDK mapping onto it")

## Context

`docs/consumption-status-v0.1.md` recorded three disjoint failure taxonomies in the CI
constellation: this library's `FailureClass`, the debt resolver's classification
categories, and the SDK's `ProviderFailureType`. Only `dependency` and `timeout` were
shared strings. The divergence stays latent only while nothing routes failures between
those components, and the constellation is now connecting them. That document named this
repository the sensible owner and deferred the decision past v0.1.

## Decision

1. `FailureClass` (`schemas/v1/definitions.schema.json` `$defs/FailureClass`, Python
   `l9_observability_core.FailureClass`) is the canonical constellation failure vocabulary.
2. A producer keeps its private taxonomy, but declares an explicit, total mapping into
   `FailureClass` as an `l9.observability.failure-class-mapping.v1` document
   (`schemas/v1/failure-class-mapping.schema.json`).
3. A mapping must be total and single-valued: every source value appears exactly once.
   A value with no faithful class maps to `unknown`; it is never dropped. Coverage of the
   producer's own enum is proven by that producer's test, because only the producer can
   enumerate it.
4. Producers vendor the two schema files they need (`failure-class-mapping.schema.json`
   and `definitions.schema.json`), pinned by SHA-256 and a source commit of this
   repository. No runtime dependency on this package is required to conform.

## Consequences

- No owned semantics change. The `FailureClass` members and their meaning are unchanged;
  extending or re-meaning them remains a breaking change under `docs/COMPATIBILITY.md`.
- The mapping schema is additive: a new schema with a new instance `schema` identifier.
  It is a declaration, not an observation event, and is not a member of
  `observability-event`.
- Owning the vocabulary confers no control authority. This repository still does not
  classify, route, retry or decide anything (`tests/test_control_authority_boundary.py`).
- First conforming producers: `Quantum-L9/l9-ci-sdk` (`ProviderFailureType`) and
  `Quantum-L9/l9-ci-debt-resolver` (classification categories).
