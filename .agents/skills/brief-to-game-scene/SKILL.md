---
name: brief-to-game-scene
description: Turn a natural-language scene brief and visual quality references into an iterated, rendered Godot scene using free asset research, optional generated-image sources, Blender authoring, deterministic GLB export, fixed-camera visual evidence, and user-gated refinement. Use when Codex must create, reproduce, improve, or finish any 3D environment or scene—regardless of genre—from a description or reference images and continue until accepted or an explicit fidelity blocker is proven.
---

# Brief to game scene

Produce the scene, not merely a plan or an isolated model. Keep technical
completion, visual progress, and user acceptance as separate states.

## Start or resume

1. Read the repository `AGENTS.md`.
2. Run `python3 pipeline.py doctor` from the package root.
3. For a new request, read [intake.md](references/intake.md), resolve material
   unknowns, then run `pipeline.py init`.
4. For an existing run, read its request/state and all retained rounds. Preserve
   fixed cameras and the previous evidence baseline.
5. Read [visual-iteration.md](references/visual-iteration.md) before making the
   visual plan. Read [quality-ladder.md](references/quality-ladder.md) before
   judging captures. These two references are mandatory for every run.

Never infer a fantasy-medieval default. Extract genre, cultural vocabulary,
period, realism/stylization, composition, and finish from the actual request.

## Route the work

### Source research

Read [asset-sourcing.md](references/asset-sourcing.md). Search existing and
free license-clean assets before scratch authoring. Record candidates,
licenses, and visual/structural rejection reasons. A downloaded asset is not
approved until neutral inspection and budget checks pass.

### Generated images

Read [generated-images.md](references/generated-images.md) before generating or
using an image. Assign each image one or more explicit roles: concept,
composition, silhouette, material reference, mask, decal, or foliage source.
Use the available image-generation tool; save the exact prompt and source hash.
Inspect the pixels. Baked lighting, perspective, seams, lettering, watermarks,
or invented detail can disqualify a source for direct conversion while leaving
it useful as a concept. Convert useful information into relightable Blender
geometry and PBR data. Generated output never approves itself.

### Blender and Godot

Read [blender-godot.md](references/blender-godot.md) before authoring or import.
Use deterministic scripts for repeatable operations and interactive tools for
inspection/refinement. Export meters, explicit origins, material channels,
collision, and an LOD plan. Audit the imported GLB in Godot before scene work.
Judge only the assembled Godot runtime scene.

### Tool bridges

If Blender/Godot MCP tools or equivalent bridges exist, read
[tool-bridges.md](references/tool-bridges.md). Use them for rapid inspection,
but keep background scripts authoritative and read changes back. Never mix a
direct edit with a stale open editor scene and then save the stale scene.

## Iterate

For each round:

1. Record the baseline, one dominant defect, one falsifiable hypothesis, and
   one quality axis.
2. Make the bounded change in Blender/Godot.
3. Validate assets and import facts.
4. Capture hardest lighting first, then neutral/daylight, at the exact frozen
   camera transforms and resolution.
5. Inspect the PNGs at context, approach, and detail/player-eye distances.
6. State the gain and largest regression. Retain, refine, or reject the change.
7. Record the lowest matching quality level and the next largest defect.
8. Continue. Do not switch to unrelated polish while a larger defect remains.

When progress stalls, run three isolated challengers: composition/naturalism,
material response, and close-range story/contact. Carry forward only retained
subsets. Restart an asset when silhouette, structure, or cultural premise is
wrong enough that surface polish cannot repair it.

## Finish truthfully

Run `pipeline.py validate-run`. Present hardest and neutral captures, technical
status, improvement versus baseline, remaining reference delta, performance,
and any fidelity ceiling. Record `user_accepted` only after explicit user
approval. If the requested bar cannot be reached within free assets, engine,
hardware, or scope, stop with reproducible evidence and concrete options.

The bundled `examples/relief-garden` is a mechanical regression fixture, not a
style template and not quality evidence for a real request.
