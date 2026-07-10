# Blender to Godot contract

## Blender

- Use meters, apply scale, and place a deliberate origin.
- Build real openings, thickness, supports, contact, and shadow depth. Textures
  do not replace secondary geometry.
- Keep base color free of baked directional light. Preserve tangent normal,
  roughness, AO, metallic, emissive, and opacity only when required.
- Use named material slots and predictable node names. Name explicit LOD meshes
  with `_LOD0`, `_LOD1`, and so on; do not let ordinary scenes draw siblings
  simultaneously.
- Make collision intentional and visually simpler than render geometry.
- Use fixed random seeds. Save build configuration and a JSON report containing
  source hashes, object count, triangles, materials, dimensions, and output.
- Export GLB/GLTF 2.0 and inspect the exported file, not only the `.blend`.

## Godot

- Import into a clean project path and wait for import completion.
- Read back mesh instances, triangles, materials, bounds, collision, and LOD
  facts. Confirm orientation and scale with a known reference.
- Verify runtime shaders actually sample every promised channel.
- Assemble the real environment with terrain, lighting, atmosphere, contact,
  and surrounding assets. A neutral turntable is diagnostic only.
- Freeze camera transforms, FOV, lighting parameters, resolution, renderer, and
  quality settings in the request before comparisons.
- Capture hardest lighting/density first and neutral/daylight second.
- Measure average, p95, and p99 frame time over a settled window at the target
  resolution. Instantaneous FPS is not performance evidence.

## Restart signals

Restart instead of patching when two or more apply: wrong silhouette or design
premise, fixes trade one primitive read for another, texture polish hides weak
structure, openings are fake, or the close gate requires replacing most of the
visible construction. Preserve the rejected version as evidence.
