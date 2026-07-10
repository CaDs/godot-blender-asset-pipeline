# Brief-to-Game-Scene Pipeline

This repository turns a natural-language visual brief into an iterated 3D scene:

```text
brief + quality references
  -> visual contract and fixed cameras
  -> free-asset search and/or generated image sources
  -> Blender asset construction and optimization
  -> Godot scene assembly and runtime rendering
  -> fixed-camera evidence and visual critique
  -> bounded refinement rounds
  -> user acceptance or an explicit fidelity blocker
```

It is deliberately genre-neutral. A modern apartment, a Mars base, a museum
room, a fantasy coast, and a stylized racing garage use the same production loop.

## What is self-contained

- `AGENTS.md` and `CLAUDE.md`: complete operating rules for coding agents.
- `.agents/skills/brief-to-game-scene/`: a discoverable Codex skill with the
  intake, image, Blender, Godot, sourcing, and visual-iteration protocols.
- `pipeline.py`: standard-library run ledger and validation CLI.
- `scripts/`: doctor, deterministic Blender/Godot smoke experiment, and clean
  copy validation.
- `templates/`: editable contracts for briefs, sources, assets, and rounds.
- `examples/relief-garden/`: a generated-image-shaped concept -> Blender GLB
  -> Godot render fixture. It proves mechanics, not a commercial visual bar.
- `tests/`: unit tests that do not need Blender or Godot.

The only non-bundled capabilities are the applications that do the actual work:
Python 3.9+, Blender 4.2+ and Godot 4.3+. OpenAI image generation is optional;
the pipeline remains valid when image generation is not useful.

## Quick start

```sh
python3 pipeline.py doctor
python3 pipeline.py init my-scene \
  --brief "A rain-soaked retro-futurist tram stop at dawn" \
  --quality-target "grounded AAA environment art" \
  --reference /absolute/path/to/reference.png
python3 pipeline.py status runs/my-scene
```

Then ask Codex or Claude:

> Use the brief-to-game-scene skill in this repository. Continue the run in
> `runs/my-scene`, show me each evidence round, and do not call it accepted
> until I approve the fixed-camera captures.

To verify the bundled mechanics:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/run_smoke.py
```

The smoke script builds a GLB in Blender, imports and audits it in Godot, and,
when a desktop renderer is available, writes four PNG captures. Use
`--audit-only` in CI or a display-less shell.

## The honest boundary

No script can certify subjective quality bars. The system
can enforce provenance, budgets, PBR contracts, fixed comparisons, capture
coverage, deterministic builds, and an iteration ledger. An agent must inspect
the rendered PNGs and the user remains the final acceptance gate. If free
assets, time, or the selected engine impose a fidelity ceiling, the run ends as
`blocked` with evidence and options—not as a false success.

See [AGENTS.md](AGENTS.md) for the full autonomous workflow and
[examples/relief-garden/README.md](examples/relief-garden/README.md) for the
mechanical regression experiment.

## Installing the skill elsewhere

Agents working from this repository discover the project-local skill under
`.agents/skills/`. To reuse only the skill, copy
`.agents/skills/brief-to-game-scene` into another repository's
`.agents/skills/` directory. Keep `pipeline.py`, `templates/`, and `scripts/`
with it when you want the complete run ledger and smoke tests.
