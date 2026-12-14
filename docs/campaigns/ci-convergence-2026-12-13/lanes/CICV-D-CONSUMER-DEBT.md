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
| D3 | lane D | MEASURED_OUTCOME | `3c4e5dd` (#78) | `c66711c` (#79) | l9-node-template#79 | PR CI, one run per side | NOT_RUN | — | billed minutes 19 to 18; test-bearing job-seconds 45 to 40 | — | post-merge PR comparison UNMEASURED (no post-merge PR run) |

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

## Decisions received (CTO ANSWER CICV-M5, 2026-12-14T04:16Z)

| Question | Answer | Outcome |
|---|---|---|
| CICV-D2-NT-1 | PR tests run in the central "Analyze (central Core)" (ADR-0016); fix node-template's contract, tests and sha-pins. | Stacked child l9-node-template#79 on #78 (ADR-0052: its files are outside #78's scope). Moves the coverage floor into `repo-test-fast`, makes ci.yml's tests and Codecov dispatch-only, removes pr-pipeline's redundant test job, SHA-pins every action, and restates `test_workflow_versions.py` on the pinned v7 major. Core `ceb6990`'s judge, with Core's scope policy and `GITHUB_REPOSITORY`: BUDGETED_FULL (exit 0) on #79's tree, FULL_PYTEST (exit 1) at base. Merge order: #79 into #78's branch, then #78. |
| CICV-D2-QWC-1 | Do not remove from any required list; use a legitimate no-test representation if one exists, else BLOCKED. | **BLOCKED, owner lane A/Core.** None exists at Core `ceb6990` or in Core#576 (`990e300`): `tools/l9_repo/contract.py` admits only `schema`, `facade`, `required_phases` and `pr_test_budget_seconds`; the judge reads an empty selection as ZERO_TESTS; the nightly runs `test`. Missing: a Core-validated contract declaration of "no test suite", with a reason, reported as an explicit non-PASS status. Wake: lane A lands it. |
| CICV-D1-ING-1 / CICV-D2-WB-1 | No blanket waiver. Merge main and publish; if the overlap is another owner's PR, name it. | Ingest: main merged (`7ff64c3`, contract + lock), validate/check/test-fast green, still blocked by ingest#7 (`fix/wire-ingest-runtime-contract`, head `b3f8107b`, owner `cryptoxdog`, 80 d dormant) - CICV-D1-ING-2. Website-Bot: blocked by Website-Bot#456 (`claude/c11-m5-ret-asm-1796765091`, head `752890ad`, owner `cryptoxdog` via the C11 campaign, "DO NOT MERGE") - CICV-D2-WB-2. |

Merged so far: l9-constellation-ingest#10 (`3b2c5c0a`), l9-observability-core#30
(`496b783b`), Cursor-Governance#2127 (`201482c8`). Hosted proof: tonight's
natural sink (08:47 UTC) and full suite (10:13 UTC).

## Decisions received (CTO ANSWER CICV-M8, 2026-12-14T04:29Z)

No overlap override is granted. Overlapping work stays committed locally and
is recorded BLOCKED; the CTO carries the routing to the founder. Work that
avoids the overlapping files is published.

| Item | Published (non-overlapping) | Held: BLOCKED on the overlapping PR |
|---|---|---|
| D2 Website-Bot | Website-Bot#462 (`d9724a5`): WB-5b, wb-design-system, wb-qap-04, seam-design citations (4 of 7 nightly failures) | Branch `agent/cicv-d/wb-required-test` (`ababa75`): post-assembly-mutations citations, census C11-L0-7, wb-qap-02. Overlap: Website-Bot#456 `claude/c11-m5-ret-asm-1796765091`, head `752890ad27f5`, author `cryptoxdog` (C11 campaign), last activity 2026-12-08T23:59Z, "DO NOT MERGE". |
| D1 ingest | l9-constellation-ingest#11 opened with a narrowed git probe (`80df237`). Codex (P1) showed that ingest's `AGENTS.md` A.4 records all six handlers as deliberate graceful degradation, "do not narrow". The correction (broad fallback kept, failure logged; `73a4777`) now overlaps ingest#7 on `factory.py` and cannot be pushed. #11's head is **not ready to merge**. | Branch `agent/cicv-d/ingest-broad-except` (`18416a9`, main merged), reworked to A.4: broad fallbacks kept; per-file failures counted in `errors` and logged, not counted as skipped; git-probe and cache-write failures logged; chunker unchanged. 5 of 11 tests fail on main's handlers. Overlap: ingest#7 `fix/wire-ingest-runtime-contract`, head `b3f8107b3f9a`, author `cryptoxdog`, last activity 2026-09-24T06:39Z. |
| D2 node-template | l9-node-template#79, now based on `main`, carries #78's commits; #78 closed as superseded (one PR per item). All 21 checks green at `c66711c`, including "Analyze (central Core)" and sha-pins (red on #73-#76 and #78). | none |

Residual (node-template owner): `make check-rules` reports 4 stale rendered
Cursor rules. Regenerating them replaces hand-maintained guidance (for
example the `uv.lock` protection rule) with template output. That is a
guidance decision, not a drift fix, so this lane does not make it.

Lesson (D1): a repository's own recorded exception policy (ingest
`AGENTS.md` A.4) outranks a scanner's narrowing heuristic. Where the
repository deliberately degrades, the defect to fix is silence, not breadth.

## D3: measured outcome

PR CI on l9-node-template, one run each, same repository and runner class,
before (#78 head `3c4e5dd`) and after (#79 head `c66711c`). Durations are
job wall seconds from the Actions jobs API. Billed minutes use GitHub's
per-job rounding up. Dollars and queue time were not measured.

| Measure | Before | After |
|---|---|---|
| Jobs | 19 | 18 |
| Billed minutes (per-job ceiling) | 19 | 18 |
| Job-seconds, all jobs | 174 | 197 |
| Test-bearing job-seconds | 45 (ci.yml suite 24, pr-pipeline `|| true` 11, Analyze contract FAIL 10) | 40 (Analyze running the suite with the coverage floor 29, ci.yml without tests 11) |
| Real suite executions | 1, plus 1 that ran no useful tests and 1 failed contract | 1, in the required check |

The +23 total job-seconds come mainly from CodeQL (30 to 49 s), which this
diff does not touch: single-run variance. Coverage parity is partial: before,
Analyze ran no tests, so the comparison is of test placement, not identical
scope. Status: MEASURED_OUTCOME (one sample per side, no repetition).

Post-merge comparison: UNMEASURED. #79 merged at 2026-12-14T06:12:28Z
(`3a03fb1`), and no `pull_request` run on l9-node-template exists after it,
so no comparable post-merge PR run is available.

## D2: natural full-suite witness (CICV-M27)

Scheduled run only, nothing dispatched (CICV-D3). Full suite: l9-ci-core run
49263986485, attempt 1, event `schedule`, created 2026-12-14T10:21:07Z, Core
`b47e057d0dca`, run conclusion `failure` (28 legs green, 2 red). Baseline:
run 49097500048, Core `afbaa1aab457`, 2026-12-13T10:18:45Z. Receipt artifacts
are named `l9-core-analyze-receipt-49263986485-1-nightly-full-suite-<owner>-<repo>`.

| Leg | Baseline job | Witness job | Revision | Conclusion | Receipt artifact id |
|---|---|---|---|---|---|
| Cursor-Governance | 151027859842 failure | 151564980177 | `201482c85a03` | success | 16742206703 |
| l9-node-template | 151027859899 failure | 151564980434 | `3a03fb1315d8` | success | 16740380039 |
| l9-constellation-ingest | 151027859914 failure | 151564980342 | `3c8d2eab196c` | success (11 collected, 11 passed) | 16740145100 |
| l9-cognitive-runtime | 151027859985 failure | 151564980372 | `47ff4312a7c4` | success | 16739302121 |
| Website-Bot | 151027859900 failure | 151564980527 | `6bfb141be586` | failure | 16739563009 |
| Quantum-Website-Cursor | 151027859957 failure | 151564980379 | `2ca0a961e0c1` | failure (contract: required mode and `.l9/repo-workflow.json` absent) | 16739617822 |

Ingest dependency audit: nightly findings sink run 49248398464 (event
`schedule`, Core `b47e057d0dca`), job 151512198560, success. `uv export
--frozen --all-packages` gave 22 pinned packages; pip-audit 2.9.0 reported
"No known vulnerabilities found". Issue #9's audit gap is closed.

Website-Bot, three failing tests at `6bfb141b`, diagnosed read-only:

- #392 `post-assembly-mutations: shape, classification and citations`: the
  M-04 citation anchor is no longer at `src/stages/SiteBuildStage.ts:262-263`.
- #520 `C11-L0-7`: census record C11-L0-017 names
  `src/build-sandbox/prevalidate.ts`, which no longer exists.
- #1801 `wb-qap-02`: the test expects the old `{active && <style ...>}` slot
  form; the component now renders `{active ? (...)}`.

All three are stale citations or assertions, and the held branch
`agent/cicv-d/wb-required-test` (`ababa75`) corrects each. Every file it
touches (`docs/campaigns/campaign-11-sce-gdr-02/integration/post-assembly-mutations.yaml`,
`tests/unit/c11-supersession.test.ts`, `tests/unit/wb-qap-02-visual-slot.test.ts`)
is also changed by open Website-Bot#456 (C11, head `752890ad`, do not merge)
and lies in C11's area, so it stays BLOCKED with C11 as owner. The missing
fixture `consumer/fixtures/replay-qap/seo-bot/absent-structured-content.json`
belongs to TODO-marked test #290 (open finding C11-L7-F08), not to a counted
failure.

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
| l9-node-template | 5 | leased | Classified: `tracing.py:45,69,85` record on the span and re-raise; `bootstrap.py:100` documented degrade with a debug log; `repo_normalizer_v1.0.0.py:228` parse error becomes a violation (fail closed). All legitimate boundaries; no change. |

### Findings resolved or classified

Cursor-Governance hits are the sink's own `results.sarif` (274
`L9-PYTHON-BROAD-EXCEPT`). An AST pass at main `99a79193` over the hit files
found 33 handlers whose body only passes, continues or returns a constant.

| Identity | Revision, path:line | Control flow | Classification | Disposition |
|---|---|---|---|---|
| CG-D1-01 | CG `99a79193`, `environment/agents/generated-data/ingress/ingest.py:183` | outbox drain after ingest: `except Exception: pass` | genuine defect (silent loss) | Logged with traceback; result stands. Cursor-Governance#2127 |
| CG-D1-02 | CG `99a79193`, `environment/agents/generated-data/orchestration/delivery_worker.py:541` | pre-drain in `run_batch`: `pass` | genuine defect (silent loss) | Logged with traceback; batch runs. #2127 |
| CG-D1-03 | CG `99a79193`, `tools/l9_agent_ui_control/runner.py:77` | Slack notify: `pass` | genuine defect (silent loss) | ImportError is a quiet no-op; other faults logged. #2127 |
| CG-D1-04 | CG `99a79193`, `.../pec/controller.py:1478` | waiver check: error means not waived | legitimate boundary (fail closed) | none |
| CG-D1-05 | CG `99a79193`, `tools/l9_agent_ui_control/executor.py:193` | selector probe: error means absent | legitimate boundary (documented) | none |
| CG-D1-06 | CG `99a79193`, `ops/scripts/tool_pattern_extractor.py:169` | analysis tool skips an unreadable row | low impact | residual, CG owner |
| CG-D1-07 | CG `99a79193`, `ops/autonomy/session_role.py:150` | role-probe fault means not a child | fail-open for child restrictions by design | CTO finding; not changed |
| CG-D1-08..34 | gates, merge policy, role probes, hooks | each converts a fault to a denial, a finding or a documented fail-open hook contract | legitimate boundaries | none |
| ING-D1-01..02 | ingest `eb900366`, `pipeline.py:56,65` (now `:60,71` at `a150effa0030`) | per-file fault counted as `skipped`, no log, run reports success | genuine defect (silent loss, false success); the breadth is A.4's deliberate graceful degradation, so legitimate boundary with logging | broad handler kept; failed file counted in `stats["errors"]` and logged `ingest.file_error` with its stage and error type. l9-constellation-ingest#13, `0359bb9`, merged `a150effa0030` |
| ING-D1-03 | ingest `eb900366`, `cache/semantic_cache.py:39` (now `:43`) | best-effort cache write: `pass` | legitimate boundary with logging (was silent) | broad handler kept; logs `semantic_cache.set_failed` with the error type. #13 |
| ING-D1-04 | ingest `eb900366`, `enumerate/factory.py:34` (now `:38-40`) | git probe falls back to the filesystem walk | legitimate boundary with logging (A.4) | `CalledProcessError` returns quietly (not a work tree); any other fault is logged `enumerate.git_probe_failed` and falls back. #11 narrowed it, which A.4 forbids; #12 (`3c8d2eab196c`) restored the breadth with logging |
| ING-D1-05..06 | ingest `eb900366`, `chunk/data_chunker.py:23,39` | JSON/YAML parse fallback to window chunks | legitimate boundary (documented degradation; content is still chunked, nothing is lost) | no change; behaviour pinned by `test_invalid_yaml_falls_back_to_window_chunks` and the key-chunking tests in #13 |

Regression proof: Cursor-Governance#2127, 3 of 5 new tests fail on the old
handlers. Ingest #13: 6 of 12 failure-semantics tests fail on the old
handlers; the YAML key-chunking test is guarded by `importorskip("yaml")`
because PyYAML is the optional `[chunking]` extra. Successor scan: pending the
next natural sink night after each merge (CG #2127 at `201482c8`, ingest #13
at `a150effa0030`). The ingest broad handlers remain `L9-PYTHON-BROAD-EXCEPT`
hits by design (A.4); the scan is expected to show the same six, now logging. Residual Cursor-Governance hits: 274 minus 3 fixed; the
classified boundaries remain hits by design.

Other finding: `environment/agents/generated-data/tests/test_ingest_memory_candidate.py`
asserts the superseded per-repository namespace `cursor-governance` (the
resolver returns `quantum-l9`, MEMORY_ORG_NAMESPACE_V1). Two tests fail at
main. The file is pinned on the no-PR baseline and not run nightly. Owner:
Cursor-Governance memory.

Each finding row records: stable identity, repository, revision/path/line,
actual control flow, expected failure semantics, classification (genuine
defect, legitimate boundary, detector false positive, already fixed,
unknown), fix or justification, regression proof and successor scan outcome.

## D3: expense measurement

Measured: see "D3: measured outcome" above.

## D-f: tainted-env subprocess findings (CICV-M37, read-only)

Rule `python.lang.security.audit.dangerous-subprocess-use-tainted-env-args`,
reproduced with semgrep 1.186.0 over the three main checkouts (529 files):
exactly four hits. The code-scanning alerts API returned 403, so the alert
records were not cross-checked. No edit, waiver or suppression was made.

| Identity | Repository @ main, path:line | Taint source | Credential to argv, logs or artifacts | Existing mitigations | Verdict |
|---|---|---|---|---|---|
| DF-1 | l9-ci-core `a33d890e606a`, `.github/actions/validate-bundle/validate.py:74` | action inputs `L9_EXECUTABLE` (argv[0]), `L9_BUNDLE`, `L9_MINIMUM_SDK_VERSION`; every caller is a Core workflow passing `steps.sdk.outputs.executable` and a fixed `.l9/runtime/<matrix>/finding-bundle.json` | none: argv is two paths and an optional version, echoed as `Executing SDK command` | list argv, no shell; executable must be an absolute executable file; bundle resolved and confined to `GITHUB_WORKSPACE` | mitigated (residual: `L9_MINIMUM_SDK_VERSION` unvalidated, one argv element, no caller sets it) |
| DF-2 | l9-ci-core `a33d890e606a`, `.github/actions/run-repository-verification/run.py:1441` (`_run_scope_tool` = `subprocess.run`) | `RUNNER_TEMP` (mkdtemp dir), `L9_REPOSITORY_WORKSPACE`, base SHA from `GITHUB_EVENT_PATH` (`pull_request.base.sha` / `merge_group.base_sha`) or `git rev-list` output | none: paths and a SHA; only the tool's last stderr line reaches the log | every base checked against `_FULL_SHA` (`^[0-9a-f]{40}$`); fixed tool path under `sys.executable -I`; list argv; 180 s timeout | mitigated (residual: `.match` with `$` accepts one trailing newline; worst case a bad revision) |
| DF-3 | Cognitive.Engine.Graphs `bd6c2b379c5f`, `tools/scanner_outcomes.py:296` | `GGSHIELD_IMAGE` env into `docker run` argv (workflow pins `gitguardian/ggshield:v1.53.0@sha256:387ad146…`) | key not in argv (`-e GITGUARDIAN_API_KEY` by name; CI context likewise); masked by Actions; outputs and summary carry outcome and reason only | `GGSHIELD_IMAGE_PATTERN.fullmatch` (release tag plus 64-hex digest) before argv is built and in the caller (CEG #642); workflow on `pull_request`/`push`, read-only permissions | mitigated (true positive of the pattern, closed by allow-list) |
| DF-4 | l9-graphiti-memory `ca7cf168b3f8`, `tools/phase6/scripts/collect_host_evidence.py:90` | `--config` JSON (via `confined()`): host, ssh_user, ssh_port, known_hosts_file | none in argv (ssh default identity); artifact stores raw `docker ps --no-trunc` and `docker info` JSON | allow-list regexes (no leading `-`, no spaces or shell characters); port 1 to 65535; known_hosts absolute without `..`; staging lock; constant remote script on stdin; BatchMode, StrictHostKeyChecking | mitigated for injection; residual: a staging container started with a secret in its command line would land in the "non-secret" evidence artifact (not observed: UNKNOWN); `.match` with `$` accepts a trailing newline |

CEG credential-disclosure path: `run_gitguardian_scan` writes ggshield's
stderr and stdout to the job log; argv carries no `--show-secrets`, so ggshield
is expected to obfuscate matched secrets. That expectation was not verified
against v1.53.0's JSON output (UNKNOWN). The API key itself never reaches argv,
the log or an output.

## D-g: duplicated CI phases (CICV-M37, measurement only)

Wall seconds per phase from the Core nightly full-suite job logs (`phase X
took`, or `+ make X` timestamps where the older baseline printed none).
Nothing was removed. Runs: natural run 49263986485 (2026-12-14, Core
`b47e057d0dca`) and baseline run 49097500048 (2026-12-13, Core `afbaa1aab457`).

l9-deploy at `ffff24128d24` (jobs 151564980120 and 151027859841):

| Phase | Command | 2026-12-14 | 2026-12-13 |
|---|---|---|---|
| setup | `make setup` | 2.9 s | 2.9 s |
| validate | `ruff check .`; `mypy src/l9_deploy`; `pytest -q --cov=l9_deploy --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=75` | 60.5 s (pytest 54.32 s, 616 passed, 86.94%) | 41.5 s (pytest 37.44 s, 616 passed) |
| check | `make check` | 1.7 s | 1.1 s |
| test | the same pytest command, byte for byte | 52.7 s (pytest 52.03 s, 616 passed, 86.94%) | 36.0 s to the result line (pytest 35.52 s, 616 passed) |

Equivalence: validate and test run the identical pytest command over the same
616 tests with the same coverage; the receipt counts both phases
(collected 616, executed 616, passed 616). The duplicated cost is the whole
test phase: 52.7 s and about 36 s on the two nights. PR CI was not measured.

Cause: l9-deploy `Repo.mk:51` declares `repo-validate: lint typecheck
repo-test ...`, so validate runs the whole `repo-test` suite before the facade
runs `repo-test` again. Before/after (CICV-M39): the rows above are the
**before**, at l9-deploy main `ffff24128d24` (still main at
2026-12-14T16:33Z). The removal is a master-owned lane
(session_01FYrDGXg8mt51XkAqRgwtG9) dropping `repo-test` from
`repo-validate`; lane D makes no l9-deploy change. **After**: pending that
lane's merge and the next natural nightly full suite; not yet measured.

Quantum-L9/.github at `56e0bb2570e3` (jobs 151564980268 and 151027859920),
validate subphases by log markers:

| Subphase | Marker | 2026-12-14 | 2026-12-13 |
|---|---|---|---|
| SHA-pin audit (governance) | to `Checked 71 uses: references.` | 11.5 s | 11.4 s |
| Semantic-foundation closure | to `PASS semantic-foundation closure` | 67.1 s | 64.4 s |
| Release-history and admission suite | `repo-validate: shallow checkout; fetching full history` to end of validate | 1578.6 s | 1531.0 s |
| validate total | `phase validate took` / `+ make check` | 1657.2 s | 1607.0 s |
| test | `phase test took` | 8.6 s | 8.6 s |

No duplication found in .github: the test phase runs a different suite (the
workflow starter validation), and that suite itself asserts that repo-check
re-runs neither the SHA-pin audit nor the semantic closure and that the
starter suite runs exactly once. Measured only; scope limited to these two
legs.

## Acceptance ledger

Row fields follow the pack's `report_row_fields`. `NOT_RUN` marks a negative
control that was not executed.

| work_id | owner | status | exact_input_revision | exact_output_revision_or_artifact_digest | merge_PR_and_checks | evidence_scope | negative_control_results_or_NOT_RUN | hosted_run_attempt_and_subject | measured_outcome | blocker_owner_and_wake_trigger | residual_obligations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D2-CR | cognitive-runtime | VERIFIED_SATISFIED | `50621935a3b7` | `47ff431` (#74) | merged upstream | contract present at main | NOT_RUN (not this lane's change) | full suite 49263986485/1 job 151564980372 at `47ff4312a7c4`: success | — | — | — |
| D2-CG | Cursor-Governance | VERIFIED_SATISFIED | `3a6f5297356d` | main `99a79193` (fix `72b95e0d`) | merged upstream | hydration dir 48 passed at main | NOT_RUN (not this lane's change) | full suite 49263986485/1 job 151564980177 at `201482c85a03`: success | — | — | — |
| D2-INGEST | l9-constellation-ingest | FIXED_AND_QUALIFIED | `eb900366acb0` | `5d034002ebb3` | l9-constellation-ingest#10, 12/12 checks green | contract validate PASS; setup/validate/check/test-fast; uv.lock reproducible; audit 21 pkgs, 0 vulns | stale lock fails `make validate` | full suite 49263986485/1 job 151564980342 at `3c8d2eab196c`: success; sink 49248398464 job 151512198560: pip-audit 22 pkgs, 0 vulns | — | — | ruff format drift (17 files, never gated); 10 Semgrep findings (D1) |
| D2-NT | l9-node-template | FIXED_AND_QUALIFIED | `5c2d93ae9273` | `3a03fb1315d8` | l9-node-template#79, 21/21 checks green | contract validate PASS; five phases exit 0; 144 tests | missing leaf, facade drift and 600 s budget each refused | full suite 49263986485/1 job 151564980434 at `3a03fb1315d8`: success | see D3 | — | `make check-rules`: 4 stale rendered rules (never gated) |
| D2-QWC | Quantum-Website-Cursor | BLOCKED | `2ca0a961e0c1` | QWC#24 `8f4d8a5`, QWC#25 `34865bb` (unmerged) | QWC#24 Analyze red at check | 42 of 60 type errors corrected on #25; no test files in frontend or backend | NOT_RUN | full suite 49263986485/1 job 151564980379 at `2ca0a961e0c1`: failure, contract absent | — | QWC owner / lane A: 18 type errors from missing modules (payments.ts 15, OnboardingWizard.tsx 3), no test suite | enrollment or a real suite |
| D2-WB | Website-Bot | BLOCKED | `6bfb141be586` | branch head `ababa75` (unpublished) | Website-Bot#462 merged (4 of 7 fixed) | 60 pass, 0 fail over the six affected files; tsc 0 errors; Biome clean | env leak fails WB-5b; loosened SAFE_CSS_VALUE fails theme; unretired census deletion fails C11-L0-7 | full suite 49263986485/1 job 151564980527 at `6bfb141be586`: failure, 3 fail (#392, #520, #1801) | — | C11: overlap with Website-Bot#456 | 18 TODO-marked open findings remain the C11 campaign's |
| D1-CG | Cursor-Governance | FIXED_AND_QUALIFIED pending CI | `99a79193` | Cursor-Governance#2127 | #2127 | 5 behaviour tests; coverage gates PASS | 3 of 5 fail on the old handlers | pending sink | — | — | CG-D1-06, CG-D1-07, stale namespace test |
| D1-ING | l9-constellation-ingest | FIXED_AND_QUALIFIED | `eb900366` | `a150effa0030` (#13 head `0359bb9`) | l9-constellation-ingest#13, 12/12 checks green, merged | 23 tests (failure semantics 13); ruff and mypy clean | 6 of 12 fail on the old handlers | successor scan pending the next natural sink | — | — | the six remain broad-except hits by design (A.4) |
| D3 | lane D | MEASURED_OUTCOME | `3c4e5dd` (#78) | `c66711c` (#79) | l9-node-template#79 | PR CI, one run per side | NOT_RUN | — | billed minutes 19 to 18; test-bearing job-seconds 45 to 40 | — | post-merge PR comparison UNMEASURED (no post-merge PR run) |
