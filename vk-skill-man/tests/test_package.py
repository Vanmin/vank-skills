"""Exercise Vank upgrades without touching installed skills or a live Git repo."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "vk-skill-man/scripts"


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.package = self.home / "test package"
        self.host = self.home / "codex/skills"
        self.bin = self.home / "bin"
        self.env = dict(os.environ, HOME=str(self.home), LOCAL_BIN_DIR=str(self.bin))
        for name in ("codex", "claude", "cursor", "agents"):
            self.env[name.upper() + "_SKILLS_DIR"] = str(self.home / name / "skills")
        for path in ("SKILL.md", "shared/vk-core-contract.md", "vk-submit/SKILL.md",
                     "vk-submit/scripts/vkpush", "vk-submit/scripts/check_vkpush_scope.py",
                     "scripts/install.sh", "scripts/uninstall.sh"):
            target = self.package / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / path, target)

    def command(self, *args, status=0):
        run = subprocess.run(args, cwd=self.package, env=self.env, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(run.returncode, status, run.stdout)
        return run.stdout

    def test_router_covers_installed_children_once(self):
        children = {p.parent.name for p in ROOT.glob("vk-*/SKILL.md")}
        routes = re.findall(r"\]\((vk-[\w-]+)/SKILL\.md\)", (ROOT / "SKILL.md").read_text())
        self.assertCountEqual(routes, children)

    def test_upgrade_and_uninstall_remove_only_our_links(self):
        self.command("bash", "scripts/install.sh", "--with-shims")
        current = self.host / "vk-submit"
        retired = self.host / "vk-retired"
        foreign = self.host / "vk-foreign"
        local = self.host / "vk-local"
        foreign.symlink_to(self.home / "other/vk-foreign")
        local.mkdir()
        for options in [("install.sh",), ("install.sh", "--with-shims"), ("uninstall.sh",)]:
            retired.symlink_to(self.package / retired.name)
            script, *flags = options
            cmd = ("bash", "scripts/" + script, *flags)
            self.assertIn(str(retired), self.command(*cmd, "--dry-run"))
            self.assertTrue(retired.is_symlink())
            self.command(*cmd)
            self.assertFalse(retired.is_symlink())
            self.assertEqual(current.is_symlink(), bool(flags))
            self.assertTrue(foreign.is_symlink())
            self.assertTrue(local.is_dir())
        self.assertFalse((self.host / "vank").is_symlink())
        self.assertFalse((self.bin / "vkpush").is_symlink())
        self.assertTrue((self.package / "vk-submit/SKILL.md").is_file())

    def test_sync_cannot_restore_retired_child(self):
        stale = self.host / "vk-retired/SKILL.md"
        stale.parent.mkdir(parents=True)
        stale.write_text("old copy")
        self.command(sys.executable, SCRIPTS / "sync_vk_skills.py", "--roots", ".", self.host)
        self.assertFalse((self.package / "vk-retired").exists())
        self.assertEqual(stale.read_text(), "old copy")
        self.assertTrue((self.host / "vk-submit/SKILL.md").is_file())

    def test_installed_vkpush_requires_scope_checker(self):
        self.command("bash", "scripts/install.sh")
        # A fake git allows only the read calls used by the two preflight checks.
        git = self.bin / "git"
        git.write_text("""#!/bin/sh
if [ "$1" = "-C" ]; then shift 2; fi
case "$1" in
  rev-parse) pwd ;;
  branch) echo main ;;
  diff) exit 1 ;;
  status) printf 'A  staged.py\\0?? unrelated.py\\0' ;;
  *) echo "unexpected git call: $*"; exit 99 ;;
esac
""")
        git.chmod(0o755)
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env["PATH"]
        cmd = (self.bin / "vkpush", "fix", "test")
        output = self.command(*cmd, status=1)
        self.assertIn("unrelated.py", output)
        self.assertNotIn("unexpected git call", output)
        (self.package / "vk-submit/scripts/check_vkpush_scope.py").unlink()
        output = self.command(*cmd, status=1)
        self.assertIn("missing scope checker", output)
        self.assertNotIn("unexpected git call", output)


if __name__ == "__main__":
    unittest.main()
