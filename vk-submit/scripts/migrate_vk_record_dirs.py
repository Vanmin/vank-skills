#!/usr/bin/env python3
"""Migrate legacy vk-* local record directories into the unified vk/<skill-key>/ layout."""

from __future__ import annotations

import argparse
import filecmp
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Stats:
    moved: int = 0
    deduped: int = 0
    conflicts: int = 0
    skipped: int = 0


def skill_key_from_legacy(name: str) -> str | None:
    if not re.fullmatch(r"vk-[a-z0-9][a-z0-9-]*", name):
        return None
    suffix = name[3:]
    return suffix or None


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def same_file(src: Path, dst: Path) -> bool:
    if src.is_file() and dst.is_file():
        return filecmp.cmp(src, dst, shallow=False)
    return False


def migrate_file(src: Path, dst: Path, stats: Stats, conflicts: list[str]) -> None:
    ensure_parent(dst)

    if not dst.exists():
        shutil.move(str(src), str(dst))
        stats.moved += 1
        return

    if same_file(src, dst):
        src.unlink()
        stats.deduped += 1
        return

    stats.conflicts += 1
    conflicts.append(f"{src} -> {dst}")


def prune_empty_dirs(path: Path, stop: Path) -> None:
    current = path
    while current != stop and current.exists():
        try:
            current.rmdir()
        except OSError:
            return
        current = current.parent


def migrate_legacy_dir(repo_root: Path, legacy_dir: Path, stats: Stats, conflicts: list[str]) -> None:
    key = skill_key_from_legacy(legacy_dir.name)
    if not key:
        stats.skipped += 1
        return
    target_root = repo_root / "vk" / key
    items = sorted(legacy_dir.rglob("*"))
    if (target_root.resolve() != target_root
            or any(p.is_symlink() or p.name in {".git", "SKILL.md"} for p in items)
            or any((target_root / p.relative_to(legacy_dir)).is_symlink() for p in items)):
        raise ValueError(f"refusing to migrate linked paths, skills or nested repositories: {legacy_dir}")
    if any((folder / ".git").exists() for folder in (repo_root, *repo_root.parents)):
        tracked = subprocess.run(["git", "ls-files", "-z", "--", legacy_dir.name, f"vk/{key}"],
                                 cwd=repo_root, capture_output=True)
        if tracked.returncode or tracked.stdout:
            raise ValueError(f"cannot verify untracked record paths: {legacy_dir}")

    for src in items:
        if src.is_dir():
            continue
        rel = src.relative_to(legacy_dir)
        migrate_file(src, target_root / rel, stats, conflicts)

    for child in sorted(legacy_dir.rglob("*"), reverse=True):
        if child.is_dir():
            prune_empty_dirs(child, legacy_dir)
    prune_empty_dirs(legacy_dir, repo_root)


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate legacy vk-* record dirs into vk/<skill-key>/.")
    parser.add_argument("--repo-root", default=".", help="Project root containing legacy record folders.")
    parser.add_argument("--apply", metavar="vk-NAME", help="Move only this confirmed record directory. Default: list candidates.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    stats = Stats()
    conflicts: list[str] = []

    legacy_dirs = [
        path
        for path in sorted(repo_root.iterdir())
        if not path.is_symlink() and path.is_dir() and skill_key_from_legacy(path.name)
        and path.name != "vk-skills" and not (path / "SKILL.md").exists()
    ]

    if not args.apply:
        for path in legacy_dirs:
            print(f"candidate={path}")
        print("Preview only. Inspect contents before using --apply vk-NAME.")
        return 0
    selected = repo_root / args.apply
    if args.apply != selected.name or selected not in legacy_dirs:
        parser.error("--apply must name one existing, unlinked legacy folder at the project root")
    try:
        migrate_legacy_dir(repo_root, selected, stats, conflicts)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    print(f"repo_root={repo_root}")
    print(f"legacy_dir_count={len(legacy_dirs)}")
    print(f"moved={stats.moved}")
    print(f"deduped={stats.deduped}")
    print(f"conflicts={stats.conflicts}")
    print(f"skipped={stats.skipped}")

    if conflicts:
        print("conflict_paths:")
        for item in conflicts:
            print(f"- {item}")
        print("[WARN] legacy vk-* migration finished with conflicts; no conflicting file was overwritten.")
        return 2

    print("[OK] legacy vk-* migration finished without conflicts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
