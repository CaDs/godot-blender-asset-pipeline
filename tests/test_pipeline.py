import argparse
import importlib.util
import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path


MODULE = Path(__file__).resolve().parents[1] / "pipeline.py"
SPEC = importlib.util.spec_from_file_location("scene_pipeline", MODULE)
pipeline = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(pipeline)


def png(path: Path, width: int, height: int) -> None:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    rows = b"".join(b"\x00" + b"\x22\x44\x66" * width for _ in range(height))
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    path.write_bytes(data)


class PipelineTests(unittest.TestCase):
    def test_slug_is_strict(self):
        self.assertEqual(pipeline.slug("Rainy Tram Stop"), "rainy-tram-stop")
        with self.assertRaises(pipeline.PipelineError):
            pipeline.slug("---")

    def test_png_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "frame.png"
            png(path, 320, 180)
            self.assertEqual(pipeline.png_dimensions(path), (320, 180))

    def test_init_is_genre_neutral_and_non_destructive(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "scene"
            args = argparse.Namespace(
                slug="orbital-lab", brief="A clean orbital laboratory", quality_target="grounded cinematic",
                reference=[], deliverable="scene and captures", width=320, height=180, fps_floor=30.0,
                seed=7, allow_paid=False, output=str(run),
            )
            pipeline.cmd_init(args)
            request = json.loads((run / "request.json").read_text())
            self.assertIn("do not assume fantasy medieval", request["genre_and_period"])
            self.assertEqual(request["technical"]["resolution"], [320, 180])
            with self.assertRaises(pipeline.PipelineError):
                pipeline.cmd_init(args)

    def test_capture_contract_rejects_wrong_resolution(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "scene"
            pipeline.cmd_init(argparse.Namespace(
                slug="test", brief="Test scene", quality_target="reference", reference=[], deliverable="captures",
                width=320, height=180, fps_floor=30.0, seed=7, allow_paid=False, output=str(run),
            ))
            pipeline.cmd_begin_round(argparse.Namespace(run=str(run), axis="composition", hypothesis="center reads", defect="weak focus"))
            wrong = Path(directory) / "wrong.png"
            png(wrong, 640, 360)
            with self.assertRaisesRegex(pipeline.PipelineError, "contract requires"):
                pipeline.cmd_add_capture(argparse.Namespace(run=str(run), file=str(wrong), kind="context", camera="fixed", lighting="neutral", renderer="Godot"))

    def test_acceptance_requires_exact_user_verdict(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "scene"
            pipeline.cmd_init(argparse.Namespace(
                slug="test", brief="Test scene", quality_target="reference", reference=[], deliverable="captures",
                width=4, height=4, fps_floor=30.0, seed=7, allow_paid=False, output=str(run),
            ))
            pipeline.cmd_begin_round(argparse.Namespace(run=str(run), axis="materials", hypothesis="depth reads", defect="flat"))
            frame = Path(directory) / "frame.png"
            png(frame, 4, 4)
            for kind in pipeline.CAPTURE_KINDS:
                pipeline.cmd_add_capture(argparse.Namespace(run=str(run), file=str(frame), kind=kind, camera=kind, lighting=kind, renderer="Godot"))
            pipeline.cmd_judge_round(argparse.Namespace(run=str(run), level="bar_candidate", gain="better", regression="none", defect="minor", decision="retain"))
            with self.assertRaisesRegex(pipeline.PipelineError, "exact explicit verdict"):
                pipeline.cmd_accept(argparse.Namespace(run=str(run), verdict="looks good"))

    def test_source_approval_requires_reviewer(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "scene"
            pipeline.cmd_init(argparse.Namespace(
                slug="test", brief="Test scene", quality_target="reference", reference=[], deliverable="captures",
                width=4, height=4, fps_floor=30.0, seed=7, allow_paid=False, output=str(run),
            ))
            source = Path(directory) / "source.bin"
            source.write_bytes(b"source")
            with self.assertRaisesRegex(pipeline.PipelineError, "reviewer"):
                pipeline.cmd_register_source(argparse.Namespace(
                    run=str(run), source_id="concept", file=str(source), role="concept", status="approved_for_intake",
                    provider="generator", source_url="", license="", license_url="", prompt="prompt", reviewer="", notes="checked",
                ))

    def test_acceptance_rejects_incomplete_capture_set(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "scene"
            pipeline.cmd_init(argparse.Namespace(
                slug="test", brief="Test scene", quality_target="reference", reference=[], deliverable="captures",
                width=4, height=4, fps_floor=30.0, seed=7, allow_paid=False, output=str(run),
            ))
            pipeline.cmd_begin_round(argparse.Namespace(run=str(run), axis="composition", hypothesis="reads", defect="weak"))
            frame = Path(directory) / "frame.png"
            png(frame, 4, 4)
            pipeline.cmd_add_capture(argparse.Namespace(run=str(run), file=str(frame), kind="context", camera="fixed", lighting="neutral", renderer="Godot"))
            pipeline.cmd_judge_round(argparse.Namespace(run=str(run), level="bar_candidate", gain="better", regression="none", defect="minor", decision="retain"))
            with self.assertRaisesRegex(pipeline.PipelineError, "incomplete evidence"):
                pipeline.cmd_accept(argparse.Namespace(
                    run=str(run), verdict="I explicitly accept the presented hardest and neutral captures",
                ))


if __name__ == "__main__":
    unittest.main()
