#!/usr/bin/env python3
"""Prepare a local vk-submit record with git baseline and scope-audit output."""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from write_vkpush_scope_record import ensure_record_file, resolve_record_path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCOPE_WRITER = SKILL_ROOT / "scripts" / "write_vkpush_scope_record.py"
START = "<!-- git-baseline:start -->"
END = "<!-- git-baseline:end -->"


def run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), check=False, capture_output=True, text=True)


def git(repo_root: Path, *args: str) -> str:
    completed = run(["git", *args], repo_root)
    if completed.returncode != 0:
        stderr = completed.stderr.strip() or completed.stdout.strip() or "git command failed"
        raise RuntimeError(f"{' '.join(args)}: {stderr}")
    return completed.stdout.strip()


def rel_to_repo(path: Path, repo_root: Path) -> str:
    try:
        return str(path.relative_to(repo_root))
    except ValueError:
        return str(path)


def replace_line(text: str, prefix: str, value: str) -> str:
    lines = text.splitlines()
    replaced = False
    for i, line in enumerate(lines):
        if line.startswith(prefix):
            lines[i] = f"{prefix} {value}".rstrip()
            replaced = True
            break
    if not replaced:
        lines.append(f"{prefix} {value}".rstrip())
    return "\n".join(lines) + "\n"


def render_git_baseline(repo_root: Path) -> str:
    status = git(repo_root, "status", "--short", "--branch")
    diff = git(repo_root, "diff", "--name-only")
    cached = git(repo_root, "diff", "--cached", "--name-only")
    stat = git(repo_root, "diff", "--stat")
    cached_stat = git(repo_root, "diff", "--cached", "--stat")
    parts = [
        "## Git Baseline Snapshot",
        START,
        "```text",
        "[git status --short --branch]",
        status or "<empty>",
        "",
        "[git diff --name-only]",
        diff or "<empty>",
        "",
        "[git diff --cached --name-only]",
        cached or "<empty>",
        "",
        "[git diff --stat]",
        stat or "<empty>",
        "",
        "[git diff --cached --stat]",
        cached_stat or "<empty>",
        "```",
        END,
    ]
    return "\n".join(parts)


def upsert_snapshot(text: str, block: str, start: str, end: str) -> str:
    """Replace the heading as well as the managed block on repeated runs."""
    if start not in text and end not in text:
        return text.rstrip() + "\n\n" + block + "\n"
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
        raise ValueError(f"invalid record markers: {start} / {end}")
    prefix = text[:text.index(start)].rstrip()
    heading = block.splitlines()[0]
    while prefix.endswith(heading):
        prefix = prefix[:-len(heading)].rstrip()
    return prefix + "\n\n" + block + text[text.index(end) + len(end):]


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare vk-submit local record and baseline.")
    parser.add_argument("--repo-root", default=".", help="Git repo root or any path inside it.")
    parser.add_argument("--record-file", help="Target record file. Defaults to ./vk/submit/submit-record_YYYYMMDD_HHMMSS_microseconds.md")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    try:
        repo_root = Path(git(repo_root, "rev-parse", "--show-toplevel"))
    except RuntimeError as exc:
        print(f"[ERROR] {exc}")
        return 1

    # Record generation must not migrate project directories or edit .gitignore.
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        record_file = resolve_record_path(repo_root, args.record_file or f"vk/submit/submit-record_{ts}.md")
        ensure_record_file(record_file)
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}")
        return 1
    scope = run([sys.executable, str(SCOPE_WRITER), "--repo-root", str(repo_root),
                 "--record-file", str(record_file)], repo_root)
    if scope.returncode:
        print(scope.stderr or scope.stdout, file=sys.stderr)
        return scope.returncode

    ignore = repo_root / ".gitignore"
    rules = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
    text = record_file.read_text(encoding="utf-8")
    text = replace_line(text, "- Project path:", str(repo_root))
    if "- Work start:" in text.splitlines():
        text = replace_line(text, "- Work start:", datetime.now().astimezone().isoformat(timespec="seconds"))
    text = replace_line(text, "- Record file path:", rel_to_repo(record_file, repo_root))
    for pattern in ("vk/", "vk-*/"):
        present = pattern in rules or f"/{pattern}" in rules
        text = replace_line(text, f"- `.gitignore` includes `{pattern}`:", "yes" if present else "no")
    text = replace_line(text, "- Before: `git status --short --branch` summary:", "see Git Baseline Snapshot below")
    text = upsert_snapshot(text, render_git_baseline(repo_root), START, END)
    record_file.write_text(text, encoding="utf-8")

    print(f"repo_root={repo_root}")
    print(f"record_file={record_file}")
    print("[OK] submit record prepared with git baseline and scope check.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
