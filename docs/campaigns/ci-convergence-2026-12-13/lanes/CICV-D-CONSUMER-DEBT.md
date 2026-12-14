# CICV-D: Observability and consumer debt

Campaign `CI-CONVERGENCE-2026-12-13`. Lane D (coding agent `cicv-d`). CTO session
`session_01FYrDGYqJDoG2k4TrygsHHK`. There is no separate auditor (CICV-D1): the
CTO qualifies each PR at its exact head (CICV-D2). Nightly witnesses are the
natural scheduled runs only (CICV-D3): sink 08:47 UTC, full suite 10:13 UTC.

Governing projection: `l9.projection/coding-agent-execution@1`, bundle
`@acbd296b0714`, verified current at `Quantum-L9/.github@56e0bb2`. This lane
leans on L9-UNKNOWN-001 (unproven stays Unknown), L9-ASSURANCE-001 (a claim
needs current evidence) and `l9.contract/validation-and-correctness@1` (no
absence-as-PASS, no weakened assertion).

This document is the lane's spec and its acceptance ledger. It changes no code.

## Scope

Write: `Quantum-L9/l9-observability-core` (exclusive), plus the consumer
repositories leased by CICV-D5, for CI and exception defects only:
Cursor-Governance, l9-constellation-ingest, Website-Bot, l9-node-template,
Quantum-Website-Cursor and l9-cognitive-runtime. Every other repository is
read-only. Core, SDK, harness, Assurance and debt repositories route to lanes
A, B and C. CONSTELLATION-ADVANCE repositories (SCE, STATE, TOPO, META) are
never edited.

## Work items

| Item | Priority | Objective |
|---|---|---|
| D2 | P1 | Root-cause each red full-suite consumer leg of run 49097500048 and the ingest dependency audit. Fix at the owner, route a common Core cause to lane A once, or record BLOCKED with owner and next proof. |
| D1 | P1 | Fix a bounded, prioritized set of genuine broad-exception defects with behavior tests. Record every finding's identity, revision/path/line, classification and successor scan. |
| D3 | P1/P2 | One comparable before/after expense measurement with coverage parity, from existing telemetry (Core #574), or an explicit `unmeasured` status. No new observability system. |

## D2: current-head census

Baseline: Core `nightly-full-suite.yml` run 49097500048 (schedule, Core head
`afbaa1aa`), 2026-12-13. Sink run 49089340838.

### The four contract legs

Diagnostics were compared before any change. All four print the identical
line from Core's `run-repository-verification/run.py`:

```text
repository verification: FAIL (contract; required mode and .l9/repo-workflow.json absent)
```

Core's `contract-policy.json` (Core `a74d656`) lists all four under
`required_repositories`, and `resolve_mode` assigns `required` from that list.
The verdict is correct: each repository lacked its execution contract.
**This is not a Core defect.** The repair belongs to each consumer, through
Core's own `tools.l9_repo reconcile --facade make-v2`. Nothing was routed to
lane A for this cause.

| Leg | Job | Revision at baseline | Root cause | Disposition |
|---|---|---|---|---|
| l9-cognitive-runtime | 151027859985 | `50621935a3b7` | no execution contract | Already fixed upstream by cognitive-runtime #74 (`47ff431`, make-v2). No change by this lane. |
| l9-node-template | 151027859899 | `5c2d93ae9273` | no execution contract | Contract installed: l9-node-template#78. Blocked on CTO-QUESTION CICV-D2-NT-1 (see below). |
| l9-constellation-ingest | 151027859914 | `eb900366acb0` | no execution contract | Contract installed: l9-constellation-ingest#10. |
| Quantum-Website-Cursor | 151027859957 | `2ca0a961e0c1` | no execution contract, and **no test suite** | BLOCKED: a contract would need a `test` phase that passes over zero tests (absence-as-PASS). CTO-QUESTION CICV-D2-QWC-1. |

### Cursor-Governance (job 151027859842, `3a6f5297356d`)

Two failures in `ops/graphiti/hydration/test_hydration.py`. The baseline
revision did not contain the CIR-L6 repair `72b95e0d` ("repair the two
hydration tests #2033 broke"). GitHub compare reports `3a6f529` and `72b95e0d`
as diverged; `72b95e0d` is an ancestor of main. At main `99a79193` both tests
pass, and so does the whole `ops/graphiti/hydration/` directory (48 passed).
Status: VERIFIED_SATISFIED at main, pending tonight's nightly.

### Website-Bot (job 151027859900, `41f2573bfff2`)

`make test` (`repo-test`, `--scope=local`) reports 7 failures plus 18 `TODO`
results that the TAP runner does not count. PR CI stays green because the PR
check runs the bounded `test-fast`, which never runs these files. Running them
at #457's parent (`8c6f653`) attributes each failure:

| Test | Cause | Repair |
|---|---|---|
| wb-5b-child-env "npm/astro commands receive no factory secret" | #406 (`3df0130`, ADR-0023 §3) made the sandbox the default build; the runner is called only under explicit `SITE_BUILD_ISOLATION=host`. #406 pinned site-build's test and missed this one. | Pin host isolation in the test. |
| wb-design-system "fonts only from the catalog" | #406 (ADR-0023 §1) moved the inline `@font-face` into `lib/shellDesign.ts`. | Restate against `shellDesign.ts`, plus no inline `<style>`. |
| wb-qap-04 "layout tokens only behind opt-in gates" | #406 removed the inline `style=` attribute. | Restate against `shellDesign.ts`, plus no `style=` on `<html>`. |
| wb-qap-02 "disabled or missing slot renders only the static section" | #406 moved the slot's inline `<style>` into `global.css`. | Restate against `global.css`, plus no `<style>` in the component. |
| c11-integration-inventory, two tests | #457 (`41f2573`) rewrote `SiteBuildStage.ts` and `presentation.ts`; the cited lines moved. | Remap every citation through an exact 8c6f653→41f2573 line map. |
| c11-supersession C11-L0-7 | #457 deleted three census files (C11-L0-017, -019, -026) under the M5 retirement plan. | Accept an absent path only when an M5 `retire` entry names that path and census id. |

Branch `agent/cicv-d/wb-required-test` (head `ababa75`) is committed and not
yet published. Publication is refused by the PR overlap gate against Website-Bot#456
(C11 M5-RET-ASM, "DO NOT MERGE"). CTO-QUESTION CICV-D2-WB-1 asks for a waiver.

### l9-constellation-ingest dependency audit (sink job 151002135901, issue #9)

`pip-audit: Incomplete, not_executed (no lock file)`. The sink accepts
`uv.lock`, `requirements.txt` or `requirements/*.lock`. The repository now
carries `uv.lock`, generated by uv 0.13.8, the version Core's toolchain lock
pins and the sink uses. Regenerating it from scratch reproduces it byte for
byte. Replaying the sink's export (`uv export --frozen --all-packages
--no-emit-workspace --no-hashes --all-groups --all-extras`) and pip-audit
2.9.0 `--no-deps` audits 21 packages with no known vulnerabilities. No new
lock format was introduced and mandatory auditing is unchanged.

## Open decisions (CTO-QUESTION)

- **CICV-D2-NT-1.** Core's expense judge grants `BUDGETED_FULL` only to the
  required phase Core's own workflow runs. A consumer workflow that runs the
  whole suite on `pull_request` or `push` is `FULL_PYTEST`, even through the
  contract's budgeted `make test-fast`. node-template's `ci.yml` does, so
  "Analyze (central Core)" is red on #73-#76 and #78. Changing the workflows
  triggers Core's `sha-pins`, which contradicts node-template's own
  `tests/test_workflow_versions.py` (it asserts the floating
  `actions/checkout@v7`). Recommended: move PR tests into Core's budgeted
  check, pin by SHA, and assert the pinned major in the test.
- **CICV-D2-QWC-1.** Quantum-Website-Cursor is enrolled as required and has
  no test suite. Recommended: lane A removes it from enrollment until a suite
  exists.
- **CICV-D2-WB-1.** Overlap waiver against Website-Bot#456.

## D1: broad-exception worklist

Source: Core `docs/campaigns/cir-2026-12-12/lanes/CIR-L14.md`. Sink run
49089340838 counts `L9-PYTHON-BROAD-EXCEPT` hits after SDK `dd10fb2` (#178)
widened the rule in place. Hits are not proven defects. The SDK rule declares
`autofix_safe: false`; there is no bulk rewrite.

| Repository | Hits (Night Three) | Owner | Lane D action |
|---|---|---|---|
| Cursor-Governance | 274 | CG (leased) | Prioritized triage: safety, transaction, data integrity, silent loss, false success |
| Cognitive.Engine.Graphs | 112 | not leased | Residual; needs a CTO lease |
| Enrichment.Inference.Engine | 108 | not leased | Residual; needs a CTO lease |
| l9-constellation-ingest | 6 (issue #9) | leased | Triage with behavior tests |
| l9-node-template | 5 | leased | Triage with behavior tests |

Each finding row records: stable identity, repository, revision/path/line,
actual control flow, expected failure semantics, classification (genuine
defect, legitimate boundary, detector false positive, already fixed,
unknown), fix or justification, regression proof and successor scan outcome.

## D3: expense measurement

Status: **unmeasured**. No comparable post-fix run exists yet. Input: Core #574
(phase duration and `tools/pr_expense_guard.py`). A comparison needs the same
test scope and comparable runners, with revisions and run attempts recorded.

## Acceptance ledger

Row fields follow the pack's `report_row_fields`. `NOT_RUN` marks a negative
control that was not executed.

| work_id | owner | status | exact_input_revision | exact_output_revision_or_artifact_digest | merge_PR_and_checks | evidence_scope | negative_control_results_or_NOT_RUN | hosted_run_attempt_and_subject | measured_outcome | blocker_owner_and_wake_trigger | residual_obligations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D2-CR | cognitive-runtime | VERIFIED_SATISFIED | `50621935a3b7` | `47ff431` (#74) | merged upstream | contract present at main | NOT_RUN (not this lane's change) | pending full suite 2026-12-14 10:13 UTC | — | — | — |
| D2-CG | Cursor-Governance | VERIFIED_SATISFIED | `3a6f5297356d` | main `99a79193` (fix `72b95e0d`) | merged upstream | hydration dir 48 passed at main | NOT_RUN (not this lane's change) | pending full suite 2026-12-14 10:13 UTC | — | — | — |
| D2-INGEST | l9-constellation-ingest | FIXED_AND_QUALIFIED | `eb900366acb0` | `5d034002ebb3` | l9-constellation-ingest#10, 12/12 checks green | contract validate PASS; setup/validate/check/test-fast; uv.lock reproducible; audit 21 pkgs, 0 vulns | stale lock fails `make validate` | pending sink 08:47 and full suite 10:13 UTC | — | CTO merge | ruff format drift (17 files, never gated); 10 Semgrep findings (D1) |
| D2-NT | l9-node-template | BLOCKED | `5c2d93ae9273` | `3c4e5dd0b4cf` | l9-node-template#78; Analyze and sha-pins red | contract validate PASS; five phases exit 0; 144 tests | missing leaf, facade drift and 600 s budget each refused | — | — | CTO: CICV-D2-NT-1 | `make check-rules`: 4 stale rendered rules (never gated) |
| D2-QWC | Quantum-Website-Cursor | BLOCKED | `2ca0a961e0c1` | — | — | no test files in frontend or backend | NOT_RUN | — | — | CTO / lane A: CICV-D2-QWC-1 | enrollment or a real suite |
| D2-WB | Website-Bot | BLOCKED | `41f2573bfff2` | branch head `ababa75` (unpublished) | — | 60 pass, 0 fail over the six affected files; tsc 0 errors; Biome clean | env leak fails WB-5b; loosened SAFE_CSS_VALUE fails theme; unretired census deletion fails C11-L0-7 | — | — | CTO: CICV-D2-WB-1 | 18 TODO-marked open findings remain the C11 campaign's |
| D1 | lane D | planned | — | — | — | worklist above | NOT_RUN | — | — | — | per-finding rows to follow |
| D3 | lane D | unmeasured | — | — | — | — | NOT_RUN | — | unmeasured | — | needs a comparable post-fix run |
