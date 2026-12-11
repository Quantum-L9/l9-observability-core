#!/usr/bin/env python3
"""Regenerate the complete source-tree MANIFEST.sha256 deterministically."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "MANIFEST.sha256"
EXCLUDED_PARTS = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist",
}
EXCLUDED_NAMES = {"MANIFEST.sha256", ".DS_Store"}


def _candidates() -> list[Path]:
    """Return the repository's files: tracked plus untracked-but-unignored.

    Gitignored local residue (``*.egg-info/`` from an editable install, tool
    state) is not part of the source tree, so recording it would make the
    committed manifest depend on the machine that regenerated it. Outside a git
    checkout (an unpacked sdist) every file is a candidate.
    """
    if (ROOT / ".git").exists():
        listed = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )
        names = {name for name in listed.stdout.decode("utf-8").split("\0") if name}
        return [ROOT / name for name in names]
    return list(ROOT.rglob("*"))


def iter_files() -> list[Path]:
    files: list[Path] = []
    for path in _candidates():
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDED_PARTS for part in rel.parts):
            continue
        if rel.name in EXCLUDED_NAMES or rel.suffix == ".pyc":
            continue
        files.append(path)
    return sorted(files, key=lambda item: item.relative_to(ROOT).as_posix())


def main() -> int:
    lines = []
    for path in iter_files():
        rel = path.relative_to(ROOT).as_posix()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {rel}")
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote MANIFEST.sha256 ({len(lines)} entries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
