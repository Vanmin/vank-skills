#!/usr/bin/env python3
"""Validate git scope before invoking vkpush.

Purpose:
- vkpush commits staged files only; still block unrelated dirty worktree files.
- Allow unstaged local records under `vk/` and `.gitignore` edits.
- Block local records in the index except for removal from tracking.
- Do not treat `vk-*` product or skill directories as records.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


ALLOWED_PREFIXES = ("vk/",)
ALLOWED_EXACT = {".gitignore"}


@dataclass
class Item:
    staged: str
    unstaged: str
    path: str


def run_git(repo_root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        check=False,
        capture_output=True,
        text=True,
        errors="surrogateescape",
    )
    if completed.returncode != 0:
        stderr = completed.stderr.strip() or completed.stdout.strip() or "git command failed"
        raise RuntimeError(f"{' '.join(args)}: {stderr}")
    return completed.stdout


def is_allowed_local(path: str) -> bool:
    return path in ALLOWED_EXACT or path.startswith(ALLOWED_PREFIXES)


def parse_status(repo_root: Path) -> list[Item]:
    # Inspect both sides of renames as separate paths. NUL framing preserves
    # literal arrows, spaces, non-ASCII names and embedded newlines.
    output = run_git(repo_root, "status", "--porcelain=v1", "-z", "--no-renames",
                     "--untracked-files=normal")
    return [Item(raw[0], raw[1], raw[3:]) for raw in output.split("\0") if raw]


def summarize(items: list[Item]) -> tuple[list[str], list[str], list[str]]:
    staged_paths: list[str] = []
    dirty_paths: list[str] = []
    blocked_paths: list[str] = []
    for item in items:
        if item.staged not in {" ", "?"}:
            staged_paths.append(item.path)
            if item.staged != "D" and item.path.startswith(ALLOWED_PREFIXES):
                blocked_paths.append(item.path)
        if item.unstaged != " " or item.staged == "?":
            dirty_paths.append(item.path)
            if not is_allowed_local(item.path):
                blocked_paths.append(item.path)
    return sorted(set(staged_paths)), sorted(set(dirty_paths)), sorted(set(blocked_paths))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check submit scope before invoking vkpush.")
    parser.add_argument("--repo-root", default=".", help="Git repository root or any path inside it.")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    try:
        top = run_git(repo_root, "rev-parse", "--show-toplevel").strip()
    except RuntimeError as exc:
        print(f"[ERROR] {exc}")
        return 1
    repo_root = Path(top)

    try:
        items = parse_status(repo_root)
    except RuntimeError as exc:
        print(f"[ERROR] {exc}")
        return 1

    staged_paths, dirty_paths, blocked_paths = summarize(items)

    print(f"repo_root={repo_root}")
    print(f"staged_count={len(staged_paths)}")
    print(f"dirty_count={len(dirty_paths)}")

    if staged_paths:
        print("staged_paths:")
        for path in staged_paths:
            print(f"- {path}")
    else:
        print("staged_paths:\n- <none>")

    if dirty_paths:
        print("dirty_paths:")
        for path in dirty_paths:
            print(f"- {path}")
    else:
        print("dirty_paths:\n- <none>")

    if not staged_paths:
        print("[BLOCK] No staged changes; vkpush is not safe to run.")
        return 2

    if blocked_paths:
        print("[BLOCK] Staged local records or unrelated unstaged changes detected.")
        print("blocked_paths:")
        for path in blocked_paths:
            print(f"- {path}")
        return 3

    print("[OK] Worktree dirty files are only vk/ records or .gitignore. vkpush will commit staged files only.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
