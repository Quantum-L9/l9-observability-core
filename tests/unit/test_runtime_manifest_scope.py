"""The runtime manifest covers the repository's files, not local residue.

Regression for R-HOBS-F2 (campaign rem-ci-meta-topo):
``scripts/regenerate_runtime_manifest.py`` walked the filesystem and recorded
every file outside a short exclusion list, including gitignored residue such as
``*.egg-info/`` from an editable install. The committed manifest therefore
depended on the machine that regenerated it (``main`` carried five
``src/l9_observability_core.egg-info/*`` entries).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "regenerate_runtime_manifest.py"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def _manifest_paths(repo: Path) -> list[str]:
    subprocess.run(
        [sys.executable, str(repo / "scripts" / SCRIPT.name)],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    lines = (repo / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    return [line.split("  ", 1)[1] for line in lines]


def _repository(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copyfile(SCRIPT, repo / "scripts" / SCRIPT.name)
    (repo / ".gitignore").write_text("*.egg-info/\nlocal-residue.txt\n", encoding="utf-8")
    (repo / "src" / "pkg").mkdir(parents=True)
    (repo / "src" / "pkg" / "module.py").write_text("x = 1\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", ".")
    _git(repo, "-c", "user.email=a@b.c", "-c", "user.name=t", "commit", "-qm", "base")
    return repo


def test_gitignored_residue_is_not_recorded(tmp_path: Path) -> None:
    repo = _repository(tmp_path)
    (repo / "src" / "pkg.egg-info").mkdir()
    (repo / "src" / "pkg.egg-info" / "PKG-INFO").write_text("residue\n", encoding="utf-8")
    (repo / "local-residue.txt").write_text("residue\n", encoding="utf-8")

    paths = _manifest_paths(repo)

    assert "src/pkg.egg-info/PKG-INFO" not in paths
    assert "local-residue.txt" not in paths


def test_tracked_and_new_unignored_files_are_recorded(tmp_path: Path) -> None:
    repo = _repository(tmp_path)
    (repo / "docs").mkdir()
    (repo / "docs" / "new.md").write_text("new\n", encoding="utf-8")

    paths = _manifest_paths(repo)

    assert paths == sorted(paths)
    assert {
        ".gitignore",
        "docs/new.md",
        "scripts/regenerate_runtime_manifest.py",
        "src/pkg/module.py",
    } <= set(paths)
    assert "MANIFEST.sha256" not in paths


def test_manifest_is_identical_with_and_without_residue(tmp_path: Path) -> None:
    repo = _repository(tmp_path)
    clean = _manifest_paths(repo)
    (repo / "src" / "pkg.egg-info").mkdir()
    (repo / "src" / "pkg.egg-info" / "SOURCES.txt").write_text("residue\n", encoding="utf-8")

    assert _manifest_paths(repo) == clean
