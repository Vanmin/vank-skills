"""Integration checks for local coding helpers, using only disposable projects."""

import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PACKAGE = Path(__file__).resolve().parents[2]
SCAFFOLD = PACKAGE / "vk-gin-init/scripts/scaffold.py"
ROADMAP = PACKAGE / "vk-roadmap/scripts/sync_roadmap_to_agents.py"
REVIEW = PACKAGE / "vk-review/scripts/vk-review_baseline.sh"
SUBMIT = PACKAGE / "vk-submit/scripts"
SCOPE = SUBMIT / "check_vkpush_scope.py"
REHEARSE = SUBMIT / "prepare_submit_dry_run.py"
MIGRATE = SUBMIT / "migrate_vk_record_dirs.py"


class CodingWorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "sample repo"
        self.root.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.root.parent), GIT_CONFIG_NOSYSTEM="1", PYTHONDONTWRITEBYTECODE="1")
        self.command("git", "init", "-q")

    def command(self, *args, status=0):
        result = subprocess.run(args, cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        return target

    def test_roadmap_sync_stays_inside_repo_and_is_idempotent(self):
        outside = self.write("../AGENTS.md", "unrelated")
        self.write("vk/roadmap/map.md", "---\nrevision: 2\n---\n# Routes\n\n- Entry point\n")
        target = self.root / "src"
        target.mkdir()
        args = (sys.executable, ROADMAP, "--target-dir", target, "--roadmap-file", "vk/roadmap/map.md")
        self.command(*args)
        self.assertEqual(outside.read_text(), "unrelated")
        agents = self.write("AGENTS.md", "Keep me\r\n")
        self.command(*args)
        self.assertIn(b"Keep me\r\n", agents.read_bytes())
        self.assertIn("- Entry point", agents.read_text())
        self.assertNotIn("revision:", agents.read_text())
        before = agents.read_bytes(), agents.stat().st_mtime_ns
        self.command(*args)
        self.assertEqual(before, (agents.read_bytes(), agents.stat().st_mtime_ns))
        self.write("vk/roadmap/map.md", "# New\n\nDifferent")
        self.command(*args)
        self.assertIn("Different", agents.read_text())
        self.assertNotIn("Entry point", agents.read_text())

    def test_broken_roadmap_markers_do_not_destroy_project_instructions(self):
        self.write("map.md", "# Project")
        for text in ("<!-- vk-roadmap:start -->\nKeep", "<!-- vk-roadmap:end -->\nKeep\n<!-- vk-roadmap:start -->"):
            agents = self.write("AGENTS.md", text)
            self.command(sys.executable, ROADMAP, "--target-dir", ".", "--roadmap-file", "map.md", status=2)
            self.assertEqual(agents.read_text(), text)

    def test_review_handles_empty_and_explicit_scope(self):
        self.write("README.md", "docs")
        self.write("vk/work/sample.py", "pass")
        self.command("bash", REVIEW, "--out-dir", "empty")
        self.assertIn("no target files", (self.root / "empty/summary.md").read_text())
        self.write("other.py", "pass")
        self.command("bash", REVIEW, "--out-dir", "docs", "--targets", "README.md")
        self.assertIn("no target files", (self.root / "docs/summary.md").read_text())
        self.command("bash", REVIEW, "--targets", status=1)

    def test_review_handles_staged_and_unstaged_paths_once(self):
        name = '中文, "file".py'
        self.write(name, "pass\n")
        self.command("git", "add", "--", name)
        self.write(name, "pass\npass\n")
        self.write("other.py", "pass\n")
        self.command("bash", REVIEW, "--out-dir", "out")
        with (self.root / "out/complexity.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertCountEqual([row["file"] for row in rows], [name, "other.py"])
        self.assertEqual(next(row["total_lines"] for row in rows if row["file"] == name), "2")

    def test_scope_rejects_staged_notes_and_literal_arrow_names(self):
        self.write("vk/work/本地.md", "notes")
        self.write("main.py", "pass")
        self.command("git", "add", "--", "main.py")
        self.command(sys.executable, SCOPE)
        dirty = self.write("unsafe -> .gitignore", "unrelated")
        self.command(sys.executable, SCOPE, status=3)
        dirty.unlink()
        self.command("git", "add", "--", "vk/work/本地.md")
        self.command(sys.executable, SCOPE, status=3)

    def test_rehearsal_leaves_product_files_and_index_intact(self):
        code = self.write("vk-api/main.go", "package main")
        self.command("git", "add", "--", "vk-api/main.go")
        index = self.command("git", "ls-files", "--stage")
        record = self.root / "vk/submit/test.md"
        args = (sys.executable, REHEARSE, "--record-file", record)
        self.command(*args)
        self.assertEqual(code.read_text(), "package main")
        self.assertFalse((self.root / ".gitignore").exists())
        self.assertEqual(self.command("git", "ls-files", "--stage"), index)
        self.assertEqual(json.loads(record.with_suffix(".dry-run.json").read_text())["review_metrics"]["target_count"], 1)
        self.write("unrelated.txt", "not staged")
        self.command(*args, status=3)
        self.assertTrue(json.loads(record.with_suffix(".dry-run.json").read_text())["risk_flags"]["scope_check_blocked"])
        for heading in ("## Git Baseline Snapshot", "## Review Baseline Artifact"):
            self.assertEqual(record.read_text().count(heading), 1)

    def test_migration_needs_a_selected_untracked_folder(self):
        code = self.write("vk-api/main.go", "package main")
        notes = self.write("vk-read/summary.md", "notes")
        self.command("git", "add", "--", "vk-api/main.go")
        self.command(sys.executable, MIGRATE)
        self.assertTrue(notes.exists())
        self.command(sys.executable, MIGRATE, "--apply", "vk-api", status=2)
        self.command(sys.executable, MIGRATE, "--apply", "vk-read")
        self.assertEqual(code.read_text(), "package main")
        self.assertEqual((self.root / "vk/read/summary.md").read_text(), "notes")
        self.assertFalse(notes.exists())

    def test_submit_refuses_output_outside_local_records(self):
        outside = self.write("../instructions.md", "keep")
        self.command(sys.executable, REHEARSE, "--record-file", outside, status=1)
        self.assertEqual(outside.read_text(), "keep")

    def test_gin_preview_matches_output_and_never_runs_go(self):
        # No network or Go dependency, even if the preview regresses.
        go = self.write("bin/go", '#!/bin/sh\necho "$*" >> ../go.calls\n')
        go.chmod(0o755)
        self.env["PATH"] = str(go.parent)
        target = self.root / "service"
        args = (sys.executable, SCAFFOLD, target, "--module", "example.org/orders",
                "--storage", "postgres", "redis")
        preview = self.command(*args, "--dry-run")
        self.assertFalse(target.exists())
        self.assertFalse((self.root / "go.calls").exists())
        self.command(*args)
        self.assertEqual((self.root / "go.calls").read_text(), "mod download\n")
        proposed = {line[2:] for line in preview.splitlines() if line.startswith("+ ")}
        actual = {str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()}
        self.assertEqual(proposed, actual)
        self.assertTrue((target / "migrations").is_dir())
        self.assertIn("example.org/orders/internal/router", (target / "cmd/server/main.go").read_text())
        config = (target / "configs/config.example.yaml").read_text()
        self.assertIn("postgres:", config)
        self.assertIn("redis:", config)
        self.assertNotIn("mongodb:", config)
        self.assertIn("0 new", self.command(*args, "--dry-run"))
        self.assertEqual((self.root / "go.calls").read_text(), "mod download\n")

    def test_gin_conflict_blocks_preview_and_creation_before_writes(self):
        original = self.write("service/internal/service/greet.go", "existing service")
        self.env["PATH"] = ""
        args = (sys.executable, SCAFFOLD, "service", "--module", "example.org/orders", "--storage", "none")
        self.command(*args, "--dry-run", status=1)
        self.command(*args, status=1)
        self.assertFalse((self.root / "service/go.mod").exists())
        self.assertEqual(original.read_text(), "existing service")


if __name__ == "__main__":
    unittest.main()
