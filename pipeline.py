#!/usr/bin/env python3
"""Run ledger and hard validation for the brief-to-game-scene workflow.

Only the Python standard library is required. Visual judgment remains an agent
and user responsibility; this CLI makes the evidence and state transitions
explicit and reproducible.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
SCHEMA_VERSION = 1
CAPTURE_KINDS = {"context", "approach", "detail", "hardest", "neutral"}
LEVELS = {"primitive_blockout", "authored_massing", "production_candidate", "bar_candidate", "user_accepted"}
ROUND_DECISIONS = {"retain", "refine", "reject"}
SOURCE_ROLES = {"concept", "composition", "silhouette", "material_reference", "mask", "decal", "foliage", "runtime_asset"}
SOURCE_STATUSES = {"source_only", "approved_for_intake", "rejected"}


class PipelineError(RuntimeError):
    pass


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise PipelineError(f"missing file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise PipelineError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PipelineError(f"expected JSON object: {path}")
    return data


def save(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def slug(value: str) -> str:
    result = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not result or len(result) > 64:
        raise PipelineError("run slug must contain 1-64 lowercase letters, digits, or hyphens")
    return result


def require(data: dict[str, Any], keys: set[str], label: str) -> None:
    missing = sorted(keys - data.keys())
    if missing:
        raise PipelineError(f"{label} missing keys: {', '.join(missing)}")


def command_version(executable: str) -> tuple[str | None, str | None]:
    path = shutil.which(executable)
    if not path:
        return None, None
    try:
        result = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=15, check=False)
        first = (result.stdout or result.stderr).strip().splitlines()[0]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        first = "version unavailable"
    return path, first


def doctor_data() -> dict[str, Any]:
    python = {"path": sys.executable, "version": sys.version.split()[0], "ok": sys.version_info >= (3, 9)}
    tools = {}
    for name in ("blender", "godot"):
        path, version = command_version(name)
        tools[name] = {"path": path, "version": version, "ok": bool(path)}
    return {
        "schema_version": SCHEMA_VERSION,
        "checked_at": now(),
        "python": python,
        "tools": tools,
        "optional": {
            "openai_image_generation": "provided by the agent environment; not required for every scene",
            "interactive_bridges": "optional acceleration; background Blender/Godot commands remain authoritative",
        },
    }


def cmd_doctor(args: argparse.Namespace) -> None:
    data = doctor_data()
    print(json.dumps(data, indent=2))
    if not data["python"]["ok"] or any(not item["ok"] for item in data["tools"].values()):
        raise PipelineError("doctor failed: Python 3.9+, Blender, and Godot must be on PATH")


def resolve_run(value: str) -> Path:
    path = Path(value).expanduser().resolve()
    if not path.is_dir():
        raise PipelineError(f"run directory does not exist: {path}")
    return path


def cmd_init(args: argparse.Namespace) -> None:
    run_id = slug(args.slug)
    run = (ROOT / "runs" / run_id) if args.output is None else Path(args.output).expanduser().resolve()
    if run.exists() and any(run.iterdir()):
        raise PipelineError(f"refusing to overwrite non-empty run: {run}")
    for relative in ("sources/raw", "sources/approved", "assets", "blender", "godot", "rounds", "reports"):
        (run / relative).mkdir(parents=True, exist_ok=True)

    references = []
    for value in args.reference:
        source = Path(value).expanduser().resolve()
        if not source.is_file():
            raise PipelineError(f"reference does not exist: {source}")
        target = run / "sources" / "approved" / source.name
        if target.exists() and digest(target) != digest(source):
            target = target.with_name(f"{target.stem}-{digest(source)[:8]}{target.suffix}")
        shutil.copy2(source, target)
        references.append({
            "path": str(target.relative_to(run)),
            "sha256": digest(target),
            "role": "quality_reference",
            "notes": "Agent must clarify whether this is quality, composition, mood, form, or material guidance.",
        })
    request = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "created_at": now(),
        "brief": args.brief.strip(),
        "quality_target": args.quality_target.strip(),
        "deliverable": args.deliverable,
        "genre_and_period": "derive from brief/references; do not assume fantasy medieval",
        "visual_thesis": "TO_BE_WRITTEN_BEFORE_AUTHORING",
        "must_have": [],
        "avoid": [],
        "assumptions": [],
        "references": references,
        "technical": {
            "engine": "Godot",
            "dcc": "Blender",
            "resolution": [args.width, args.height],
            "fps_floor": args.fps_floor,
            "free_only": not args.allow_paid,
            "deterministic_seed": args.seed,
        },
        "evidence_contract": {
            "fixed_cameras": ["context", "approach", "detail"],
            "lighting": ["hardest", "neutral"],
            "camera_transforms_frozen_after_round": 1,
            "user_is_final_gate": True,
        },
        "success_indicators": [],
        "banned_failure_modes": [],
    }
    state = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "status": "intake",
        "current_round": 0,
        "accepted": False,
        "accepted_at": None,
        "user_verdict": None,
        "largest_remaining_defect": "visual contract incomplete",
        "last_updated": now(),
        "environment": doctor_data(),
    }
    save(run / "request.json", request)
    save(run / "state.json", state)
    print(run)


def cmd_register_source(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        raise PipelineError(f"source file does not exist: {source}")
    if args.role not in SOURCE_ROLES or args.status not in SOURCE_STATUSES:
        raise PipelineError("invalid source role or status")
    target_dir = run / "sources" / ("approved" if args.status == "approved_for_intake" else "raw")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / source.name
    if source != target:
        shutil.copy2(source, target)
    record = {
        "schema_version": SCHEMA_VERSION,
        "source_id": slug(args.source_id),
        "registered_at": now(),
        "path": str(target.relative_to(run)),
        "sha256": digest(target),
        "role": args.role,
        "status": args.status,
        "provider": args.provider,
        "source_url": args.source_url,
        "license": args.license,
        "license_url": args.license_url,
        "prompt": args.prompt,
        "reviewer": args.reviewer,
        "review_notes": args.notes,
    }
    if args.status == "approved_for_intake" and not args.reviewer.strip():
        raise PipelineError("approved source requires a reviewer")
    record_path = run / "sources" / f"{record['source_id']}.json"
    save(record_path, record)
    print(record_path)


def cmd_begin_round(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    state = load(run / "state.json")
    if state.get("accepted"):
        raise PipelineError("run is already user-accepted; create a new run for further changes")
    number = int(state["current_round"]) + 1
    round_dir = run / "rounds" / f"round-{number:03d}"
    (round_dir / "captures").mkdir(parents=True, exist_ok=False)
    record = {
        "schema_version": SCHEMA_VERSION,
        "round": number,
        "created_at": now(),
        "baseline_round": number - 1 if number > 1 else None,
        "axis": args.axis,
        "hypothesis": args.hypothesis.strip(),
        "primary_defect": args.defect.strip(),
        "implementation": [],
        "asset_reports": [],
        "captures": [],
        "technical": {"import_audit": "pending", "performance": "pending", "runtime_errors": []},
        "judgment": {
            "level": None,
            "gain": None,
            "regression": None,
            "largest_remaining_defect": None,
            "decision": None,
        },
    }
    save(round_dir / "round.json", record)
    state.update({"status": "iterating", "current_round": number, "largest_remaining_defect": args.defect, "last_updated": now()})
    save(run / "state.json", state)
    print(round_dir)


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if len(data) != 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise PipelineError(f"not a valid PNG header: {path}")
    return struct.unpack(">II", data[16:24])


def current_round(run: Path) -> tuple[Path, dict[str, Any]]:
    state = load(run / "state.json")
    number = int(state.get("current_round", 0))
    if number < 1:
        raise PipelineError("no active round; run begin-round first")
    path = run / "rounds" / f"round-{number:03d}" / "round.json"
    return path, load(path)


def cmd_add_capture(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    request = load(run / "request.json")
    round_path, record = current_round(run)
    source = Path(args.file).expanduser().resolve()
    if not source.is_file():
        raise PipelineError(f"capture does not exist: {source}")
    width, height = png_dimensions(source)
    expected = tuple(request["technical"]["resolution"])
    if (width, height) != expected:
        raise PipelineError(f"capture is {width}x{height}; contract requires {expected[0]}x{expected[1]}")
    if args.kind not in CAPTURE_KINDS:
        raise PipelineError(f"invalid capture kind: {args.kind}")
    target = round_path.parent / "captures" / f"{args.kind}.png"
    shutil.copy2(source, target)
    existing = [item for item in record["captures"] if item["kind"] != args.kind]
    existing.append({
        "kind": args.kind,
        "path": str(target.relative_to(run)),
        "sha256": digest(target),
        "dimensions": [width, height],
        "camera": args.camera,
        "lighting": args.lighting,
        "renderer": args.renderer,
    })
    record["captures"] = sorted(existing, key=lambda item: item["kind"])
    save(round_path, record)
    print(target)


def cmd_judge_round(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    round_path, record = current_round(run)
    if args.level not in LEVELS - {"user_accepted"}:
        raise PipelineError("judge-round cannot grant user acceptance")
    if args.decision not in ROUND_DECISIONS:
        raise PipelineError("invalid round decision")
    record["judgment"] = {
        "level": args.level,
        "gain": args.gain.strip(),
        "regression": args.regression.strip(),
        "largest_remaining_defect": args.defect.strip(),
        "decision": args.decision,
        "judged_at": now(),
    }
    save(round_path, record)
    state = load(run / "state.json")
    state.update({"status": "awaiting_user" if args.level == "bar_candidate" else "iterating", "largest_remaining_defect": args.defect, "last_updated": now()})
    save(run / "state.json", state)
    print(round_path)


def cmd_accept(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    if args.verdict.strip() != "I explicitly accept the presented hardest and neutral captures":
        raise PipelineError("acceptance requires the exact explicit verdict string shown in --help")
    round_path, record = current_round(run)
    warnings = validate_round(run, record, require_judgment=True)
    if warnings:
        raise PipelineError("cannot accept incomplete evidence: " + "; ".join(warnings))
    record["judgment"]["level"] = "user_accepted"
    record["judgment"]["user_verdict"] = args.verdict
    record["judgment"]["accepted_at"] = now()
    save(round_path, record)
    state = load(run / "state.json")
    state.update({"status": "accepted", "accepted": True, "accepted_at": now(), "user_verdict": args.verdict, "largest_remaining_defect": record["judgment"]["largest_remaining_defect"], "last_updated": now()})
    save(run / "state.json", state)
    print("accepted")


def cmd_block(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    state = load(run / "state.json")
    if state.get("accepted"):
        raise PipelineError("an accepted run cannot be marked blocked")
    report = {
        "schema_version": SCHEMA_VERSION,
        "recorded_at": now(),
        "reason": args.reason.strip(),
        "evidence": args.evidence,
        "options": args.option,
        "statement": "The requested visual bar is not being silently lowered.",
    }
    if not report["reason"] or not report["evidence"] or len(report["options"]) < 1:
        raise PipelineError("blocked status requires a reason, evidence, and at least one option")
    save(run / "reports" / "fidelity-blocker.json", report)
    state.update({"status": "blocked", "largest_remaining_defect": args.reason, "last_updated": now()})
    save(run / "state.json", state)
    print(run / "reports" / "fidelity-blocker.json")


def validate_request(data: dict[str, Any]) -> list[str]:
    require(data, {"schema_version", "run_id", "brief", "quality_target", "visual_thesis", "technical", "evidence_contract", "references"}, "request")
    warnings = []
    if not data["brief"].strip() or not data["quality_target"].strip():
        raise PipelineError("brief and quality_target are required")
    if data["visual_thesis"] == "TO_BE_WRITTEN_BEFORE_AUTHORING":
        warnings.append("visual thesis is not complete")
    if len(data.get("success_indicators", [])) == 0:
        warnings.append("success indicators are empty")
    for ref in data["references"]:
        require(ref, {"path", "sha256", "role", "notes"}, "reference")
    return warnings


def validate_round(run: Path, record: dict[str, Any], require_judgment: bool = False) -> list[str]:
    require(record, {"round", "axis", "hypothesis", "primary_defect", "captures", "technical", "judgment"}, "round")
    warnings = []
    kinds = {item["kind"] for item in record["captures"]}
    for required_kind in ("context", "approach", "detail", "hardest", "neutral"):
        if required_kind not in kinds:
            warnings.append(f"round {record['round']} missing {required_kind} capture")
    for capture in record["captures"]:
        path = run / capture["path"]
        if not path.is_file() or digest(path) != capture["sha256"]:
            raise PipelineError(f"capture missing or hash mismatch: {path}")
    if require_judgment and not record["judgment"].get("decision"):
        raise PipelineError("current round has not been judged")
    return warnings


def validate_run(run: Path) -> list[str]:
    request = load(run / "request.json")
    state = load(run / "state.json")
    warnings = validate_request(request)
    require(state, {"schema_version", "run_id", "status", "current_round", "accepted", "largest_remaining_defect"}, "state")
    if state["run_id"] != request["run_id"]:
        raise PipelineError("request/state run_id mismatch")
    frozen_captures: dict[str, tuple[Any, ...]] = {}
    for number in range(1, int(state["current_round"]) + 1):
        record = load(run / "rounds" / f"round-{number:03d}" / "round.json")
        warnings.extend(validate_round(run, record, require_judgment=number < int(state["current_round"])))
        for capture in record["captures"]:
            signature = (capture["camera"], capture["lighting"], capture["renderer"], tuple(capture["dimensions"]))
            if capture["kind"] in frozen_captures and frozen_captures[capture["kind"]] != signature:
                raise PipelineError(
                    f"round {number} changed frozen {capture['kind']} capture settings: "
                    f"{frozen_captures[capture['kind']]} -> {signature}"
                )
            frozen_captures.setdefault(capture["kind"], signature)
    if state["accepted"] and state["status"] != "accepted":
        raise PipelineError("accepted state must have status=accepted")
    if state["accepted"] and warnings:
        raise PipelineError("accepted run has incomplete evidence: " + "; ".join(warnings))
    return warnings


def cmd_validate_run(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    warnings = validate_run(run)
    print(json.dumps({"ok": True, "warnings": warnings}, indent=2))


def cmd_status(args: argparse.Namespace) -> None:
    run = resolve_run(args.run)
    state = load(run / "state.json")
    request = load(run / "request.json")
    result = {
        "run": str(run),
        "brief": request["brief"],
        "quality_target": request["quality_target"],
        "status": state["status"],
        "current_round": state["current_round"],
        "accepted": state["accepted"],
        "largest_remaining_defect": state["largest_remaining_defect"],
    }
    print(json.dumps(result, indent=2))


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    doctor = sub.add_parser("doctor", help="verify Python, Blender, and Godot")
    doctor.set_defaults(func=cmd_doctor)

    init = sub.add_parser("init", help="create a non-destructive scene run")
    init.add_argument("slug")
    init.add_argument("--brief", required=True)
    init.add_argument("--quality-target", required=True)
    init.add_argument("--reference", action="append", default=[])
    init.add_argument("--deliverable", default="navigable Godot scene plus fixed-camera PNG evidence")
    init.add_argument("--width", type=int, default=1920)
    init.add_argument("--height", type=int, default=1080)
    init.add_argument("--fps-floor", type=float, default=60.0)
    init.add_argument("--seed", type=int, default=20260711)
    init.add_argument("--allow-paid", action="store_true")
    init.add_argument("--output", help="explicit run directory; defaults to runs/<slug>")
    init.set_defaults(func=cmd_init)

    source = sub.add_parser("register-source", help="copy and hash a source with provenance")
    source.add_argument("run")
    source.add_argument("source_id")
    source.add_argument("--file", required=True)
    source.add_argument("--role", choices=sorted(SOURCE_ROLES), required=True)
    source.add_argument("--status", choices=sorted(SOURCE_STATUSES), default="source_only")
    source.add_argument("--provider", required=True)
    source.add_argument("--source-url", default="")
    source.add_argument("--license", default="")
    source.add_argument("--license-url", default="")
    source.add_argument("--prompt", default="")
    source.add_argument("--reviewer", default="")
    source.add_argument("--notes", required=True)
    source.set_defaults(func=cmd_register_source)

    begin = sub.add_parser("begin-round", help="freeze a bounded visual hypothesis")
    begin.add_argument("run")
    begin.add_argument("--axis", required=True)
    begin.add_argument("--hypothesis", required=True)
    begin.add_argument("--defect", required=True)
    begin.set_defaults(func=cmd_begin_round)

    capture = sub.add_parser("add-capture", help="copy, hash, and validate a fixed-camera PNG")
    capture.add_argument("run")
    capture.add_argument("--file", required=True)
    capture.add_argument("--kind", choices=sorted(CAPTURE_KINDS), required=True)
    capture.add_argument("--camera", required=True)
    capture.add_argument("--lighting", required=True)
    capture.add_argument("--renderer", default="Godot")
    capture.set_defaults(func=cmd_add_capture)

    judge = sub.add_parser("judge-round", help="record evidence-based agent judgment")
    judge.add_argument("run")
    judge.add_argument("--level", choices=sorted(LEVELS - {"user_accepted"}), required=True)
    judge.add_argument("--gain", required=True)
    judge.add_argument("--regression", required=True)
    judge.add_argument("--defect", required=True)
    judge.add_argument("--decision", choices=sorted(ROUND_DECISIONS), required=True)
    judge.set_defaults(func=cmd_judge_round)

    accept = sub.add_parser("accept", help="record explicit user acceptance")
    accept.add_argument("run")
    accept.add_argument("--verdict", required=True, help='must equal: I explicitly accept the presented hardest and neutral captures')
    accept.set_defaults(func=cmd_accept)

    blocked = sub.add_parser("block", help="record a proven fidelity blocker without lowering the bar")
    blocked.add_argument("run")
    blocked.add_argument("--reason", required=True)
    blocked.add_argument("--evidence", action="append", default=[], help="capture/report/path demonstrating the blocker")
    blocked.add_argument("--option", action="append", default=[], help="concrete path forward; supply one or more")
    blocked.set_defaults(func=cmd_block)

    validate = sub.add_parser("validate-run", help="validate run ledger, hashes, and evidence coverage")
    validate.add_argument("run")
    validate.set_defaults(func=cmd_validate_run)
    status = sub.add_parser("status", help="show concise run state")
    status.add_argument("run")
    status.set_defaults(func=cmd_status)
    return p


def main() -> int:
    try:
        args = parser().parse_args()
        args.func(args)
        return 0
    except PipelineError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
