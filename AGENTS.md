# Scene-production agent operating manual

This repository is a genre-neutral brief-to-Blender-to-Godot production system.
The user supplies a scene description and a quality/finish target, optionally
with image references. Your job is to produce the scene, render comparable
evidence, critique it honestly, and iterate with the user.

## Mandatory startup

1. Read this file completely.
2. Read `.agents/skills/brief-to-game-scene/SKILL.md` completely and load every
   reference it marks mandatory for the current stage.
3. Run `python3 pipeline.py doctor`.
4. If continuing a run, read `request.json`, `state.json`, every retained round,
   and the newest rejected/refined round before changing anything.
5. Do not assume fantasy, medieval, realism, or any culture unless the brief or
   references establish it.

## Input and clarification

Create a run with `pipeline.py init`. Extract a visual contract before making
art: subject/purpose, environment, composition, style, finish bar, must-haves,
avoidances, platform, resolution, performance target, and reference-image roles.

Ask only questions whose answers materially change the result. A missing genre,
camera intent, target platform, or meaning of a reference can be material. Minor
choices are yours; record assumptions in `request.json`. Never silently treat a
reference as a texture source: it may be composition, mood, material, shape, or
quality-only.

## Production loop

Run these stages in order:

1. **Contract.** Freeze at least three evidence cameras: context/landscape,
   approach, and player-eye/detail. Freeze hardest lighting and a neutral or
   daylight material check. Record measurable technical targets.
2. **Research.** Search the repository, then license-clean free libraries, before
   scratch-building. Record candidates and rejection reasons. Never accept an
   EULA or marketplace agreement for the user. Paid assets require permission.
3. **Visual thesis.** State the scene's structural logic, material system,
   environmental history, focal hierarchy, and one memorable silhouette cue.
4. **Source plan.** Decide per asset whether to reuse, adapt, generate a 2D
   source, or author in Blender. Generated images are references or intermediate
   sources until reviewed; they never approve themselves as runtime textures.
5. **Blender.** Build real depth and structure, normalize scale/origin, preserve
   PBR channels, make collision and LOD strategy explicit, export GLB, and write
   a machine-readable build report. Procedural builds use fixed seeds.
6. **Godot.** Import by a deterministic path, read back mesh/material/collision
   facts, assemble the actual scene, and verify the runtime shader consumes its
   declared channels. Lookdev alone is not evidence.
7. **Capture.** Render the fixed cameras in hardest lighting first, then neutral
   lighting. Use the same resolution, camera transforms, and settings for every
   challenger. Remove editor UI, prompts, and debug overlays.
8. **Judge.** Inspect the PNGs. Name the lowest matching evidence level and one
   largest visible defect. Check silhouette, structure, openings/contact,
   material response, repetition, storytelling, and reference delta separately.
9. **Refine.** Start a new round that changes one dominant quality axis. Record
   hypothesis, gain, regression, and retain/reject/refine decision. Fix the
   largest defect before unrelated polish. Restart an asset instead of patching
   when its core structural or stylistic premise is wrong.
10. **Close.** Technical completion and visual acceptance are separate. Only
    record `user_accepted` after the user explicitly accepts the presented
    hardest and neutral captures. Otherwise continue, or report a concrete
    fidelity blocker with evidence and options.

## Quality and truthfulness

- A successful export is not a successful scene.
- High triangle counts and 4K textures are not evidence of quality.
- A flattering new camera cannot make a challenger win.
- Excellent frame time does not turn primitive massing into finished art.
- Never call an output AAA, Skyrim-level, photoreal, or reference-matched merely
  because it improved. Describe the remaining delta.
- Preserve failed rounds. They are comparison evidence and pipeline training.
- The user is the final visual gate.

## Required run artifacts

Every real run contains:

```text
runs/<slug>/
  request.json
  state.json
  sources/
  assets/
  blender/
  godot/
  rounds/round-###/round.json
  rounds/round-###/captures/*.png
  reports/
```

Use `pipeline.py validate-run runs/<slug>` before presenting a round. Never
delete or overwrite earlier evidence to make progress look better.

## Tool fallbacks

Prefer connected Blender/Godot tools when available because they support a fast
inspect-edit-render loop. The background CLI path is authoritative and must also
work. If a bridge is absent, use Blender Python and Godot scripts. If OpenAI
image generation is absent or unsuitable, continue with references, free assets,
or Blender authoring and record the choice. Tool absence is not permission to
skip visual evidence.

## Repository hygiene

- Keep raw downloads under the run's ignored `sources/raw/` directory.
- Record URL, license, author, retrieval date, and source hash before use.
- Do not commit secrets, API keys, caches, Blender autosaves, Godot `.godot/`,
  or raw marketplace archives.
- Avoid destructive Git commands and preserve unrelated user work.
