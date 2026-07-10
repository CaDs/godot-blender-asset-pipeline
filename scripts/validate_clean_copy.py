#!/usr/bin/env python3
"""Copy the package without caches/generated output and prove it still works."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def ignored(_directory: str, names: list[str]) -> set[str]:
    ignored_names = {name for name in names if name in {".git", ".godot", "__pycache__", ".DS_Store"}}
    ignored_names.update(name for name in names if name.endswith((".pyc", ".import")))
    ignored_names.update(name for name in names if name == "fixture.ppm")
    return ignored_names


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", action="store_true")
    args = parser.parse_args()
    base = Path(tempfile.mkdtemp(prefix="brief-to-scene-clean-"))
    target = base / "godot-blender-asset-pipeline"
    shutil.copytree(ROOT, target, ignore=ignored)
    generated = target / "examples" / "relief-garden" / "godot" / "generated"
    if generated.exists():
        shutil.rmtree(generated)
    captures = target / "examples" / "relief-garden" / "captures"
    if captures.exists():
        shutil.rmtree(captures)
    commands = [
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
        [sys.executable, "scripts/run_smoke.py", "--audit-only"],
    ]
    try:
        for command in commands:
            result = subprocess.run(command, cwd=target, text=True, check=False)
            if result.returncode != 0:
                return result.returncode
        print(f"CLEAN_COPY_OK {target}")
        return 0
    finally:
        if not args.keep:
            shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
