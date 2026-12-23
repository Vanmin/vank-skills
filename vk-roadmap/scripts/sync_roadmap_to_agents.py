#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

START_MARKER = "<!-- vk-roadmap:start -->"
END_MARKER = "<!-- vk-roadmap:end -->"


def project_root(target: Path) -> Path:
    # A Git worktree can have a .git file. Outside Git, stay at the target.
    return next((p for p in (target, *target.parents) if (p / ".git").exists()), target)


def find_agents(start_dir: Path) -> Path | None:
    current = start_dir.resolve()
    root = project_root(current)
    while True:
        candidate = current / "AGENTS.md"
        if candidate.is_symlink():
            raise ValueError(f"refusing to modify a linked instruction file: {candidate}")
        if candidate.is_file():
            return candidate
        if current == root:
            return None
        current = current.parent


def extract_title_and_summary(roadmap_text: str, roadmap_path: Path, project_root: Path) -> str:
    if START_MARKER in roadmap_text or END_MARKER in roadmap_text:
        raise ValueError("roadmap contains reserved AGENTS markers")
    if roadmap_text.startswith("---\n"):
        _, separator, roadmap_text = roadmap_text[4:].partition("\n---\n")
        if not separator:
            raise ValueError("unclosed roadmap frontmatter")
    lines = roadmap_text.split("<!-- vk:history:start -->", 1)[0].splitlines()
    heading = next((line for line in lines if line.startswith("#")), "# Roadmap")

    summary_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        summary_lines.append(re.sub(r"^[-*+]\s+", "", stripped))
        if len(summary_lines) >= 6:
            break

    rel_roadmap = os.path.relpath(roadmap_path, project_root)
    body = "\n".join(f"- {line}" for line in summary_lines) or "- See the roadmap document."
    return (
        f"{START_MARKER}\n"
        f"## VK Roadmap\n\n"
        f"- Source: `{rel_roadmap}`\n"
        f"- Title: `{heading.lstrip('#').strip()}`\n"
        f"- Managed by: `vk-roadmap`\n\n"
        f"{body}\n"
        f"{END_MARKER}\n"
    )


def upsert_agents(agents_path: Path, managed_block: str) -> bool:
    text = agents_path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    managed_block = managed_block.replace("\n", newline)
    if START_MARKER in text or END_MARKER in text:
        if (text.count(START_MARKER) != 1 or text.count(END_MARKER) != 1
                or text.index(START_MARKER) > text.index(END_MARKER)):
            raise ValueError("ambiguous roadmap markers, leaving AGENTS.md unchanged")
        start = text.index(START_MARKER)
        end = text.index(END_MARKER) + len(END_MARKER)
        new_text = text[:start] + managed_block.rstrip() + text[end:]
    else:
        if text and not text.endswith(newline):
            text += newline
        if text and not text.endswith(newline * 2):
            text += newline
        new_text = text + managed_block
    if new_text == text:
        return False
    agents_path.write_bytes(new_text.encode("utf-8"))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync roadmap summary into the nearest AGENTS.md inside the project.")
    parser.add_argument("--target-dir", required=True, help="Target project directory.")
    parser.add_argument("--roadmap-file", required=True, help="Generated roadmap markdown file.")
    args = parser.parse_args()

    target_dir = Path(args.target_dir).expanduser().resolve()
    roadmap_file = Path(args.roadmap_file).expanduser().resolve()

    if not target_dir.is_dir():
        raise SystemExit(f"[ERROR] target-dir does not exist or is not a directory: {target_dir}")
    if not roadmap_file.is_file():
        raise SystemExit(f"[ERROR] roadmap-file does not exist: {roadmap_file}")

    if not roadmap_file.is_relative_to(project_root(target_dir)):
        parser.error("roadmap-file must be inside the target project")
    try:
        agents_path = find_agents(target_dir)
        if agents_path is None:
            print("[INFO] no project AGENTS.md found")
            return 0
        if agents_path == roadmap_file:
            raise ValueError("roadmap-file cannot be the instruction file")
        managed_block = extract_title_and_summary(
            roadmap_file.read_text(encoding="utf-8"), roadmap_file, agents_path.parent,
        )
        changed = upsert_agents(agents_path, managed_block)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"[OK] {'updated' if changed else 'unchanged'} AGENTS.md: {agents_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
