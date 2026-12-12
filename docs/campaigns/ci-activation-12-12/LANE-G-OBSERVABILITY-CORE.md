# Lane G (P2) — Observability Core adoption census (ci-activation-12-12)

## Spec

**Objective.** Census the outputs of the debt Resolver, the CI SDK and CI Core
against this repository's five adoption states. Activate only an existing,
compatible projection, through configuration or binding. Where none exists,
record the smallest missing binding (one line, with its owner).

**Operator law.** Connect, activate, integrate only; nothing new.

**Non-goals.** No new platform, format or projection; no nightly dispatch; no
CI schedule edits; no change to any other repository.

**Acceptance.** This document: an adoption-state table (source output, adoption
state, evidence, smallest next binding), published as a docs PR here.

## Revisions read

| Repository | Revision |
|---|---|
| `Quantum-L9/l9-observability-core` | `171534b` (`main`) |
| `Quantum-L9/l9-ci-debt-resolver` (Resolver) | `93c7da3` (`main`) |
| `Quantum-L9/l9-ci-sdk` (SDK) | `0ce94d7` (`main`) |
| `Quantum-L9/l9-ci-core` (Core) | `156c8ed` (`main`) |

## The five adoption states

[`docs/ADOPTION_CONTRACT.md:16-22`](../../ADOPTION_CONTRACT.md) defines them,
in order: `CONTRACT_ONLY`, `PROJECTION_IMPLEMENTED`, `RUNTIME_REACHABLE`,
`HANDOFF_ACTIVE`, `DURABLE_CONSUMPTION_PROVED`. A system "MUST NOT claim a later
state without evidence for every earlier state" (`:14`). The first state needs
"Dependency or contract fixture plus schema/model conformance" (`:18`). Fixtures
"are never evidence that the named component currently emits the event at
runtime" (`:71-74`).

So any output with no dependency and no contract fixture sits **below
`CONTRACT_ONLY`**. This census calls that `NOT_ADOPTED`. It is the absence of
every state, not a sixth state.

## Method

1. **Importers.** An org code search for `l9_observability_core` found no
   reference from Resolver, SDK or Core. The only hits outside this repository
   are birth-runner templates (`l9-repo-template`, `Mack-5.0`, `IdeaOS`), a
   Cursor-Governance discovery note, and one `l9-cognitive-runtime` test.
2. **Dependencies.** No source declares this package:
   * Resolver: `pyproject.toml:14-17` (`jsonschema`, `pyyaml`).
   * SDK: `pyproject.toml:12-16` (`jsonschema`, `referencing`, `pyyaml`).
   * Core: `pyproject.toml:18-19` (dev extra `PyYAML`, `types-PyYAML`). Core
     declares no runtime dependencies.
3. **Fixtures.** `examples/fixtures/` holds no Resolver, SDK or Core fixture.
   It holds `cog-compile-span`, `deploy-outcome`, `goose-tool-call`,
   `ops-context-span`, `pe-attempt` and three `example-*` events.
4. **Projections.** Every projection the sources own targets a different
   boundary:
   * SDK `l9_ci/integration/observation.py:1,17-18` projects into the **L9
     Assurance** observation boundary (`l9.observation` 1.0.0).
   * SDK `l9_ci/integration/projection.py:1` projects a finding bundle to an
     agent-review payload.
   * Resolver `src/l9_debt_resolver/feedback/observation.py:1` projects a
     classification onto a resolution outcome for the Intelligence feedback
     event.
   * Core has none.

   None of these emits this repository's `observability-event` families
   (`docs/EVENT_CATALOG.md:30-56`).
5. **Activation.** There is no existing compatible projection, so there was
   nothing to activate by configuration or binding. Nothing was activated, and
   no file outside this document changed.

This matches the repository's own record, `docs/consumption-status-v0.1.md:20-24`
("No repository in the L9 CI debt constellation consumes this library").

## Adoption-state table

The nearest event family is the one in `docs/EVENT_CATALOG.md` that the output
would project onto. It is shown so a later projection lane knows where it
lands. It is not a claim that one exists.

| Source | Output (schema, file:line) | Nearest family | Adoption state | Evidence | Smallest next binding (one line, owner) |
|---|---|---|---|---|---|
| Resolver | `l9.resolver-attempt/v1`, `schemas/resolver/resolver-attempt.schema.json:3,25` | `attempt` (`EVENT_CATALOG.md:36`) | `NOT_ADOPTED` | no dependency (`pyproject.toml:14-17`), no fixture, no projection | Resolver: add `"l9-observability-core @ git+https://github.com/Quantum-L9/l9-observability-core@v1.0.0"` to `pyproject.toml:14` `dependencies` |
| Resolver | `l9.ci-failure-classification/v1`, `schemas/resolver/ci-failure-classification.schema.json:3,22` | `failure` (`:48`) | `NOT_ADOPTED` | same | same line (one dependency serves every Resolver output) |
| Resolver | `l9.resolution-event/v1`, `schemas/resolver/resolution-event.schema.json:3,28` | `outcome` (`:56`) | `NOT_ADOPTED` | same; its projection targets Intelligence (`feedback/observation.py:1`) | same line |
| Resolver | `l9.intelligence-feedback-event/v1`, `schemas/resolver/intelligence-feedback-event.schema.json:3,25` | `outcome` (`:56`) | `NOT_ADOPTED` | same; consumed by Intelligence, not by this core | same line |
| SDK | `l9.observation` 1.0.0, `l9_ci/schemas/v1/observation.schema.json:4,67-68` | `validation` (`:44`) | `NOT_ADOPTED` | no dependency (`pyproject.toml:12-16`); projected to Assurance (`integration/observation.py:1`), not here | SDK: add `"l9-observability-core @ git+https://github.com/Quantum-L9/l9-observability-core@v1.0.0"` to `pyproject.toml:12` `dependencies` |
| SDK | `l9.gate-result/v1`, `l9_ci/schemas/v1/gate-result.schema.json:3,20` | `validation` (`:44`) | `NOT_ADOPTED` | same | same line |
| SDK | `ProviderFailure`, `l9_ci/schemas/v1/provider-failure.schema.json:3-4` (`ProviderFailureType`, `l9_ci/contracts/failure.py:9-19`) | `failure` (`:48`) | `NOT_ADOPTED` | same; taxonomy shares only `timeout` / `dependency` with `FailureClass` (`src/l9_observability_core/enums.py:41-52`; `docs/consumption-status-v0.1.md:36-41`) | same line |
| SDK | `l9.finding-bundle/v1`, `l9_ci/schemas/v1/finding-bundle.schema.json:3,24` | none (findings are not execution observations) | `NOT_ADOPTED` (out of family) | no event family covers findings | none: no family to bind to; not an adoption gap |
| Core | `l9.core-analyze-receipt/v4`, `.l9/core-analyze-receipt.schema.json:3,35` | `validation` (`:44`) | `NOT_ADOPTED` | no runtime dependencies (`pyproject.toml:18-19`), no fixture, no projection | Core: add `"l9-observability-core @ git+https://github.com/Quantum-L9/l9-observability-core@v1.0.0"` to `pyproject.toml:19` `dev` extra |
| Core | `l9.core-artifact-handoff/v1`, `.l9/core-artifact-handoff.schema.json:17` | none (artifact handoff) | `NOT_ADOPTED` (out of family) | no event family covers artifact handoff | none: not an adoption gap |
| Core | nightly findings sink (SARIF, rolling issue), `tools/nightly_sink.py:2-11` | none (findings) | `NOT_ADOPTED` (out of family) | findings go to code scanning, the system of record (`:9-11`) | none: not an adoption gap |
| Core | `l9.deployed.v1` event, `.l9/deployed-event.schema.json` | `outcome` (`:56`) | `NOT_ADOPTED` | Core validates the event, it does not produce it (producer: `l9-deploy`) | none in Core; the producer's own binding is outside this census |

## What the one line does and does not reach

The dependency line is the smallest missing binding. It is the dependency half
of `CONTRACT_ONLY`'s minimum evidence (`ADOPTION_CONTRACT.md:18`). The other
half, schema/model conformance, needs a contract fixture or test in the
producer. That is the next owner step. It is not done here, because it would be
a new artifact in another repository.

The package is not on PyPI (`https://pypi.org/pypi/l9-observability-core/json`
returns 404). Its only release channel is the `v1.0.0` tag, hence the
`git+…@v1.0.0` form. Any later state (`PROJECTION_IMPLEMENTED` onward) needs a
producer-owned projection, which the operator law for this campaign excludes.

## Step results

| Step | Result | Evidence |
|---|---|---|
| census | PASS | table above; 12 outputs across 3 sources, file:line each |
| activate existing compatible projection | ADVISORY (nothing to activate) | no projection from any source targets this core (Method 4) |
| record smallest binding | PASS | one dependency line per source (Resolver, SDK, Core), owner named |
