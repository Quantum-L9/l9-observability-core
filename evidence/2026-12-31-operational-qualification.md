# Operational qualification — 2026-12-31 (telemetry lane)

Transition from integration to operational qualification, per Founder
directive "Transition to operational qualification" (2026-12-31T22:36-04).
All timestamps UTC unless noted. Deployed is never claimed as proven;
every item below names the evidence actually read.

## Releases and deployments executed (existing machinery)

Releases ran through Core's release engine (`tools.l9_release`, schema
`l9.release/v1`) via the Cursor-Governance front door
(`ops/scripts/l9_release.py`, Core pin `a86b0154`), dispatched through
the factory schedule in Quantum-L9/l9-repo-template. Versions follow the
operator's approved release order recorded in l9-state
(`release-approvals/`, PR #158: "One general Founder release order is
sufficient"; CC 0.5.0 and FG 0.5.0 named).

| Product | Merge | Release dispatch | Tag/Release | l9-deploy run | Live check |
|---|---|---|---|---|---|
| l9-command-center 0.5.0 | PR #38 `3b251af` 2027-01-01T02:49:50Z | repo-template run 53078425495 success | v0.5.0 | 53078974269 success | `/health` → `{"status":"ok","version":"0.5.0"}`; `DEPLOY_RESULT=v0.5.0` → DEPLOYED on 10.90.20.10, image `ghcr.io/quantum-l9/l9-command-center@sha256:bf1c3d6a…3889` |
| l9-feedback-gateway 0.5.0 | PR #27 `7a0f627` 2027-01-01T02:49:55Z | repo-template run 53078436387 success; then `l9-release.yml` on tag (run 53078614868 success) | v0.5.0 | 53078992942 success | `/health` → `{"status":"ok"}` 200; `/metrics` public 404 (runtime network only, by design) |

Both merges were confirmed by the Founder ("merge both") before
execution. Duplicate telemetry-CTO bump PRs prepared in parallel
(CC #40, FG #29) were withdrawn with pointers to the lane PRs; no
duplicate release exists.

Gate v1.6.1 (locks at SDK 1.4.1, PR #207) was already released and
deployed before this window (l9-deploy run 53077275390, 02:40Z).

## Production state read back (2027-01-01T03:00–03:08Z)

- Command Center 0.5.0: `/health` 200 `version 0.5.0`. Authenticated
  surface (`/`, `/ready`, `/openapi.json`) correctly returns 401
  `authentication required` without a token; `/metrics` public 404.
- Feedback Gateway 0.5.0: `/health` 200; `/metrics` public 404
  (served on the runtime network only).
- Gate 1.6.1: `/v1/health` healthy, environment prod. `/v1/ready`:
  **all 8 required actions routable** — converge/enrich/enrich-and-sync/
  graph-inference-result → `enrichment-engine` (healthy); match/sync/
  outcomes/resolve → `graph` (healthy); no problems reported.
  `/metrics` public 404 (runtime network only). `/v1/registry`
  requires `X-Admin-Token`. `/v1/execute` requires a signed
  TransportPacket (unauthenticated probe refused with validation
  errors, as designed).
- C2 edge TLS **recovered**: `governance.…/health` 200
  (l9-governance 5.2.1), `ops.…/health` 200 (l9-ops-mcp 0.7.1),
  `memory.…/openapi.json` 200 (L9 Graphite Memory 3.4.13, MCP at
  `/mcp`). MCP `initialize` on all three now reaches the server and
  returns 401 `missing or invalid bearer token` — transport fixed,
  authentication is the remaining gate. The Manus MCP connectors still
  point at the legacy `*.167-233-222-27.sslip.io` hostnames, which
  EOF; connector hostnames need repointing to the canonical hosts.

## OR dispositions

- **OR-04** (one trace Gate→worker): Gate 1.6.1 deployed with PR #199
  classification; workers run corrected SDK. Live trace read-back
  still requires an authenticated Command Center/Tempo read — token
  not bound on this surface. Not claimed proven.
- **OR-06** (canonical observation kept by a second system): producer
  (l9-deploy) and consumer (CC) both deployed; CC now 0.5.0.
  `DURABLE_CONSUMPTION_PROVED` still needs the authenticated CC read
  of run 52586208992 (or a later run, e.g. the 0.5.0 deploys above)
  with its event digest. Token bind is the only gate.
- **OR-08** (Gate metrics readable by anyone): **superseded by
  evidence** — Gate 1.6.1 `/metrics` is 404 on the public address;
  metrics are served on the runtime network only. The merged-not-
  deployed concern is closed by the v1.6.1 deployment.
- **OR-10** (State answers failed): Gate-side classification deployed
  (PR #199 in v1.6.0/v1.6.1). State adoption PR #157 merged
  (23aa9e07, regenerated node image) but State has **no approved
  version in the operator's release order** and is not yet
  released/deployed on 1.4.1[telemetry]; the live not_found-vs-failed
  split remains owed. Owner release decision required.

## Detection-to-resolution loop

Not yet demonstrated end-to-end from this surface: it requires the
authenticated CC read (OR-06) showing a deployment observation —
the two 0.5.0 deploy runs (53078974269, 53078992942) are exactly the
kind of real events to read once the token is bound. No artificial
incident was created.

## Irreducible Founder/owner actions (consolidated)

1. **Bind `L9_COMMAND_CENTER_TOKEN`** for this surface (Infisical
   machine identity `L9_INFISICAL_CLIENT_ID/SECRET`, or
   `L9_COMMAND_CENTER_TOKEN_FILE`). The existing client
   (`ops/command_center_client.py`) then reads CC 0.5.0 and OR-06 can
   be proved. Today it answers: "not bound on this surface;
   operational evidence is unknown, not healthy."
2. **Provision the State Gate identity** (`claude-code-state-v1`,
   vault `L9_STATE_SIGNING_PRIVATE_KEY_CLAUDE_CODE`) via the existing
   `cto_state_backend.py` path — gates State checkpoint recovery.
3. **Decide a State release version** under the general release order
   (record approval in l9-state `release-approvals/` like the other
   nine) so 0.1.4 with the regenerated node image can release/deploy
   — gates the OR-10 live split.
4. **Repoint Manus MCP connectors** from `*.sslip.io` to the canonical
   `*.quantumaipartners.com` hosts and complete OAuth for
   `l9-memory-manus-oauth` (user card) — gates hosted memory/governance
   tool access from Manus. Edge TLS itself is fixed.
5. Owner decisions already filed: EIE#672 (direct-OTEL vs SDK extra),
   Memory#453 (v1 channel).
