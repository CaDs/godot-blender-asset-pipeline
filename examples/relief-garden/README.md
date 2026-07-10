# Relief garden mechanical fixture

This genre-neutral fixture proves the complete file path:

1. `make_fixture_concept.py` creates a deterministic raster concept source.
2. Blender loads and hashes that source, reconstructs its motif as real relief
   geometry, assigns PBR materials, creates collision, and exports GLB + JSON.
3. Godot imports the GLB, audits it, assembles a small environment, and renders
   context, approach, detail, hardest, and neutral fixed-camera PNGs.

It is intentionally small and redistributable. It is a regression test of the
mechanics, not a promise that procedural fixture art matches a user's target.
Real runs replace the fixture builder and Godot scene with brief-specific work
while retaining the same contracts and evidence loop.
