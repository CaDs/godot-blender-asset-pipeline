# Claude scene-production instructions

Follow [AGENTS.md](AGENTS.md) as the binding operating manual. Load
`.agents/skills/brief-to-game-scene/SKILL.md` before working on a scene. Use
`pipeline.py` as the run ledger and validation interface. Do not substitute a
successful Blender export or Godot launch for captured visual evidence, and do
not mark a run accepted without the user's explicit visual verdict.

The pipeline is genre-neutral. Infer visual language from the brief and its
references; never default to fantasy-medieval content. Use images as optional
concept, composition, mask, decal, material, or silhouette sources only after
their role is recorded and reviewed. Rebuild relightable geometry/PBR data in
Blender where needed, render the assembled scene in Godot, and iterate on the
largest visible defect using fixed comparison cameras.
