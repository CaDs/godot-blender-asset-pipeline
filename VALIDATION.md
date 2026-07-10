# Validation record — 2026-07-11

Validated on macOS with Python 3.9.6, Blender 5.1.2, Godot 4.7, and an Apple M4
Max. The package does not depend on Amra project files or its local agent skills.

## Checks passed

- Project skill validation: `quick_validate.py` passed and generated
  `agents/openai.yaml`.
- Unit tests: 7/7 passed.
- Deterministic concept source: valid 256×256 PNG, SHA-256
  `652432a7a3e83530064977844f37f0468ec591e2ab9dc9472f50a7b27e07b000`.
- Blender build: 9,360 triangles including collision, 13 mesh objects, three
  materials, GLB and JSON build report emitted.
- Godot import/read-back: 12 visible mesh instances, 9,348 visible triangles,
  three materials, two collision nodes.
- Godot desktop rendering: context, approach, detail, hardest, and neutral PNGs
  written at exactly 960×540 and inspected. The first approach camera was
  rejected for foreground occlusion and recaptured from the frozen clear axis.
- Clean-copy test: the package was copied to an empty temporary directory after
  excluding generated GLBs, Godot cache, captures, and bytecode; all seven unit
  tests and the complete concept→Blender→GLB→Godot audit passed again.

Run the same checks with:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/run_smoke.py
python3 scripts/validate_clean_copy.py
```

The fixture captures demonstrate mechanics only. They deliberately remain
primitive fixture art and are not evidence that a user's subjective quality bar
has been reached.
