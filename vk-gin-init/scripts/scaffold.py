#!/usr/bin/env python3
"""Generate a Gin project from the bundled scaffold files."""

import argparse
import re
import subprocess
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[1] / "assets"
CONFIG = Path("configs/config.example.yaml")
TEMPLATE_MODULE = "example.com/gin-service"
STORAGE_OPTIONS = ("mongo", "postgres", "redis")


def read_templates(directory: Path) -> dict[Path, str]:
    return {
        path.relative_to(directory): path.read_text(encoding="utf-8")
        for path in sorted(directory.rglob("*"))
        if path.is_file() and path.name not in {".DS_Store", "Thumbs.db"}
    }


def scaffold(target: Path, module: str, storage: set[str], *, dry_run: bool = False) -> None:
    files = read_templates(ASSETS / "base")
    for store in STORAGE_OPTIONS:
        if store in storage:
            templates = read_templates(ASSETS / "storage" / store)
            files[CONFIG] += "\n" + templates.pop(CONFIG)
            files.update(templates)

    output = {
        target / path: template.replace(TEMPLATE_MODULE, module)
        for path, template in files.items()
    }
    additions = {}
    for path, contents in output.items():
        if path.resolve() != path or any(
            parent.exists() and not parent.is_dir() for parent in path.parents
        ):
            raise ValueError(f"cannot write scaffold path: {path}")
        if path.exists() and (
            not path.is_file() or path.read_text(encoding="utf-8") != contents
        ):
            raise ValueError(f"existing path conflicts with scaffold: {path}")
        if not path.exists():
            additions[path] = contents

    if dry_run:
        print(f"Preview for {target}: {len(additions)} new, {len(output) - len(additions)} unchanged")
        for path in additions:
            print(f"+ {path.relative_to(target)}")
        return

    for path, contents in additions.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as file:
            file.write(contents)

    download_modules(target)


def download_modules(target: Path) -> None:
    try:
        subprocess.run(["go", "mod", "download"], cwd=target, check=True)
    except FileNotFoundError as error:
        raise RuntimeError("go mod download failed: go is not installed") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"go mod download failed with exit code {error.returncode}") from error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Destination project directory")
    parser.add_argument("--module", required=True, help="Go module path")
    parser.add_argument("--storage", required=True, nargs="+", choices=("none", *STORAGE_OPTIONS))
    parser.add_argument("--dry-run", action="store_true", help="Check conflicts and list additions without writing or downloading.")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9._~/-]+", args.module) or any(
        part in ("", ".", "..") for part in args.module.split("/")
    ):
        parser.error("provide a valid Go module path")
    storage = set(args.storage)
    if "none" in storage and len(storage) > 1:
        parser.error("select none by itself, or select one or more storage options")

    try:
        target = args.target.expanduser().resolve()
        scaffold(target, args.module, storage, dry_run=args.dry_run)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")

    if not args.dry_run:
        print(f"Gin scaffold ready in {target}")


if __name__ == "__main__":
    main()
