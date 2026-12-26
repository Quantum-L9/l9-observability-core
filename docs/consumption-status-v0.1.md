# Consumption status in constellation v0.1

> **2026-12-26: superseded for release 1.0.0.** The library now has two consumers. l9-deploy makes one
> `OutcomeEvent` for each deployment (its ADR 0032), and l9-command-center parses it, checks its digest and
> keeps it. Both are merged; the first production deployment that carries them has not run. See the
> [campaign register](campaigns/observability-resurrection-01/register.yaml), OR-06. The text below is the
> state of v0.1.

## What this library owns

`l9-observability-core` owns observation and event contracts, canonical
digests, and correlation validation. It is a backend-neutral Python utility
library.

It does **not** schedule, gate, admit, dispatch, retry, or mutate. This is not
a promise about intent — the package contains no mechanism to do any of those
things. It is frozen event models, canonicalisation, digesting, and
side-effect-free validators. `tests/test_control_authority_boundary.py` keeps
that true by asserting the public API exposes no control verb and that every
exported callable belongs to a contract family.

On retry specifically: `AttemptEvent.retry_reason` and `FailureEvent.retryable`
record what a producer observed. Describing a retry is a contract concern.
Owning the decision to retry is not, and no callable here implies otherwise.

## Consumption status: unconsumed

**No repository in the L9 CI debt constellation imports this library in
v0.1.** It has no runtime consumers. Its own CI is `.github/workflows/ci.yml`
and `deep-plan.yml` (the make-v2 phases Core dispatches); those run this
repository's checks and wire nothing into another component.

This is stated plainly because the alternative — a clean, well-specified
contract library sitting in an architecture diagram — reads as an active
component to anyone who has not searched for its importers. Being unconsumed is
not a defect; presenting it as integrated would be.

Two facts follow, and neither is a criticism of this repository:

- Nothing downstream would notice if this library's boundary drifted, which is
  why the boundary test above exists rather than relying on integration
  pressure.
- The constellation currently has three disjoint failure taxonomies with no
  mapping between them: this library's `FailureClass`, the debt resolver's
  classification categories, and the SDK's `ProviderFailureType`. Only
  `dependency` and `timeout` are shared strings. That is latent rather than
  active precisely because nothing routes failures between these components —
  it becomes a real divergence the moment they connect.

## Failure vocabulary: decided

The failure-vocabulary decision deferred here is taken in
[ADR-0001](adr/ADR-0001-failure-class-vocabulary-owner.md): `FailureClass` is the
constellation failure vocabulary. Producers keep their private taxonomies and
declare an explicit, total mapping into it as an
`l9.observability.failure-class-mapping.v1` document
(`schemas/v1/failure-class-mapping.schema.json`), validated against vendored,
digest-pinned copies of this repository's schemas. The SDK
(`ProviderFailureType`) and the debt resolver (classification categories) are
the first conforming producers.

Declaring a mapping is not consumption of this package and wires no runtime
path: nothing here routes, classifies or decides, and the boundary test above
still holds.
