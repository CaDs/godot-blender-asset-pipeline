#!/usr/bin/env python3
"""Run the bundled raster -> Blender -> GLB -> Godot audit/render experiment."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "relief-garden"
GODOT_PROJECT = EXAMPLE / "godot"
CAPTURES = EXAMPLE / "captures"


class SmokeError(RuntimeError):
    pass


def run(command: list[str], label: str, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    print(f"[{label}] {' '.join(command)}", flush=True)
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=timeout, check=False)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    if result.returncode != 0:
        raise SmokeError(f"{label} failed with exit code {result.returncode}")
    return result


def dimensions(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise SmokeError(f"invalid PNG: {path}")
    return struct.unpack(">II", header[16:24])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-only", action="store_true", help="skip desktop PNG rendering")
    parser.add_argument("--blender", default=shutil.which("blender"))
    parser.add_argument("--godot", default=shutil.which("godot"))
    args = parser.parse_args()
    if not args.blender or not Path(args.blender).is_file():
        raise SmokeError("Blender executable not found; pass --blender")
    if not args.godot or not Path(args.godot).is_file():
        raise SmokeError("Godot executable not found; pass --godot")

    concept = EXAMPLE / "concept" / "fixture.png"
    run([sys.executable, str(ROOT / "scripts" / "make_fixture_concept.py"), str(concept)], "concept")
    run([args.blender, "--background", "--factory-startup", "--python", str(EXAMPLE / "blender" / "build_fixture.py")], "blender", 300)
    glb = GODOT_PROJECT / "generated" / "relief_fixture.glb"
    build_report = GODOT_PROJECT / "generated" / "relief_fixture.build.json"
    if not glb.is_file() or not build_report.is_file():
        raise SmokeError("Blender did not produce the expected GLB and report")

    run([args.godot, "--headless", "--editor", "--path", str(GODOT_PROJECT), "--import", "--quit"], "godot-import", 180)
    audit = run([args.godot, "--headless", "--path", str(GODOT_PROJECT), "-s", "res://audit.gd"], "godot-audit", 120)
    audit_line = next((line for line in audit.stdout.splitlines() if line.startswith("AUDIT_JSON ")), None)
    if audit_line is None:
        raise SmokeError("Godot audit did not emit AUDIT_JSON")
    audit_data = json.loads(audit_line.removeprefix("AUDIT_JSON "))

    capture_records = []
    if not args.audit_only:
        CAPTURES.mkdir(parents=True, exist_ok=True)
        for old in CAPTURES.glob("*.png"):
            old.unlink()
        run([args.godot, "--path", str(GODOT_PROJECT), "--", f"--capture-dir={CAPTURES}"], "godot-render", 180)
        for kind in ("context", "approach", "detail", "hardest", "neutral"):
            path = CAPTURES / f"{kind}.png"
            if not path.is_file():
                raise SmokeError(f"Godot did not write {path}")
            size = dimensions(path)
            if size != (960, 540):
                raise SmokeError(f"{path.name} has dimensions {size}, expected 960x540")
            capture_records.append({"kind": kind, "path": str(path.relative_to(ROOT)), "dimensions": list(size), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})

    report = {
        "schema_version": 1,
        "ok": True,
        "mode": "audit-only" if args.audit_only else "full-render",
        "concept_sha256": hashlib.sha256(concept.read_bytes()).hexdigest(),
        "glb_sha256": hashlib.sha256(glb.read_bytes()).hexdigest(),
        "blender": json.loads(build_report.read_text()),
        "godot_audit": audit_data,
        "captures": capture_records,
        "statement": "Mechanical path proven; no subjective quality claim.",
    }
    CAPTURES.mkdir(parents=True, exist_ok=True)
    (CAPTURES / "smoke-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (SmokeError, subprocess.TimeoutExpired) as exc:
        print(f"SMOKE_FAIL: {exc}", file=sys.stderr)
        raise SystemExit(2)
