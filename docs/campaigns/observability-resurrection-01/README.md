# L9-OBSERVABILITY-RESURRECTION-01

One telemetry stack, one instrumentation and one configuration point for every Quantum-L9 service.

- [`register.yaml`](register.yaml): ownership, reuse, findings, evidence and open decisions.
- [`adoption.yaml`](adoption.yaml): every repository and what it still needs.

## Milestones

| Milestone | State |
|---|---|
| A. First activation | Reached in production: real metrics from Gate, State, CEG and EIE |
| B. Shared org capability | Built and released; Gate, CEG, EIE and State still need deployments that carry it |
| C. Shared operational intelligence | Partial: Command Center, agents and Cursor-Governance read one snapshot; every deployment since 2026-12-26 stores its observation, and the released Command Center cannot read it yet (OR-06) |

## Runbook

**What is wrong now?** Read Command Center: view `health`, metrics `infra.observability` and `infra.traces`, or view
`actions`. Each answer carries a snapshot digest; cite it.

| State | Means | Do |
|---|---|---|
| healthy | data arrived recently | nothing |
| degraded, unreachable, stale | data says so, a scrape failed, or data stopped | read the service's row, then its trace |
| uninstrumented | deployed, and nothing arrived | it says nothing about health; see `adoption.yaml` |
| not covered | on a host the store cannot reach | use that service's public health address |

**Instrument a node.** Depend on `constellation-node-sdk` with the `telemetry` extra and deploy. Add no code and no
variable: l9-deploy sets the address and the identity.

**The stack itself.** [l9-command-center `docs/runbooks/telemetry.md`](https://github.com/Quantum-L9/l9-command-center/blob/main/docs/runbooks/telemetry.md).

**Turn it off for one service.** Set `OTEL_SDK_DISABLED=true` in its deployment contract and deploy it. A stopped
collector needs no action: services drop what they cannot send.
