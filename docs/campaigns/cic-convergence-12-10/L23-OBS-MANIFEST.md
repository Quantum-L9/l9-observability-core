# L23-OBS-MANIFEST — regenerate the stale MANIFEST.sha256 (cic-convergence-12-10, closure)

Brief-SHA256: 8affb27fc05314b06ce73302aad4712fd0b7dedf54ff2f8fa9c359cf3f886df8
(sha256 of the builder brief's OBJECTIVE through NON-GOALS sections, as received by the lane builder)

## Objective

After the bot merges #13, #17, #19, #21 and #22, `MANIFEST.sha256` on `main`
(1c192dc402ac81ec45b16913dd13438856d802cf) no longer matches the tree.
Regenerate it with the repository's own generator, exactly as #17 did, from a
clean clone of current `main`. Change nothing else except this file.

## Write paths

- `MANIFEST.sha256` (generator output only)
- This file

## Generator

`scripts/regenerate_runtime_manifest.py` (also `make regenerate-manifest`,
`Repo.mk`), the generator #17 named in its commit message. It hashes every file
under the repository root except `.git`, virtualenv/cache directories, `build`,
`dist`, `.DS_Store`, `*.pyc` and the manifest itself. That includes
`src/l9_observability_core.egg-info/*`, which `uv sync` builds. So the
generator runs after the CI-pinned environment sync, as #17 did:

```
git clone https://github.com/Quantum-L9/l9-observability-core   # main @ 1c192dc
uv sync --locked --extra dev        # uv 0.12.10, the CI pin (.github/workflows/ci.yml)
python3 scripts/regenerate_runtime_manifest.py
```

## Drift found on clean main

Running the generator on a clean clone of `main` @ 1c192dc changed 5 of 179
entries. Every one is a file that a bot merge changed without regenerating the
manifest:

| Path | Changed by |
|---|---|
| `.github/CODEOWNERS` | #13 (governance sync) |
| `.github/dependabot.yml` | #13 (governance sync) |
| `.github/workflows/ci.yml` | #13 / #19 (actions/checkout) |
| `requirements-repo-runtime.txt` | #21 / #22 (dependency bumps) |
| `uv.lock` | #21 / #22 (dependency bumps) |

The five `egg-info` entries matched on clean main. Adding this file then changes
the manifest by one new entry for it, plus `egg-info/SOURCES.txt`, which lists
`docs/**/*.md` through `MANIFEST.in`. So the manifest was regenerated again
after this file was added, and after `uv sync` rebuilt `SOURCES.txt`. The
committed manifest matches the final tree.

## Who reads MANIFEST.sha256

- **CI** (`.github/workflows/ci.yml`, on `pull_request` and on `push` to
  `main`): no step reads it. It runs `uv sync`, ruff and the fast pytest suite.
- **Repository tooling**: `tools/l9_repo` `verify_checksum_manifest` reads it
  from `structural_validate`, which `agent-check` and the repository-local
  `push` subcommand call. `Repo.mk` deliberately exposes no push verb, so no
  push path runs it. And on `main` @ 1c192dc `agent-check` stops before the
  manifest check (exit 2, `config missing keys: $schema, agent_contracts, …`):
  `.l9/repo-workflow.json` is the `l9.repo-execution/v2` facade descriptor, not
  the config schema `tools/l9_repo` expects. So no executed check reads the
  manifest today.
- `tools/check_workflow_integrity.py` and `scripts/inventory_check.py` check
  only that the file exists.

Owner follow-ups (not done here; no new features in this lane):

1. Whether a CI or push-time check should verify `MANIFEST.sha256`, so a bot
   merge cannot leave it stale again.
2. The `tools/l9_repo agent-check` config mismatch above, which leaves the
   existing verifier unreachable.

## Acceptance

- One PR; its diff is limited to `MANIFEST.sha256` and this file; the PR body
  carries the generator command and the before/after evidence.
- Green at the live head, `mergeable_state` clean, not behind `main`; no test
  skipped or weakened.

## Non-goals

Any other file; a new manifest check; dependency changes; other repositories.
