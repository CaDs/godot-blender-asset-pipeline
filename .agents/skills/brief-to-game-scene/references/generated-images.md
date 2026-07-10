# Generated image contract

Generated images are optional intermediate sources. Choose them when a 2D
exploration can clarify composition, silhouette, motif, mask, decal, foliage,
or material direction faster than blind 3D iteration.

Before generation, state the image role and conversion plan. Prompt for the
requirements of that role, not a vague beauty image. Save provider/tool, model
when known, exact prompt, reference inputs, timestamp, output dimensions, and
SHA-256. Start every source at `source_only`.

Inspect at full resolution for text, watermark, baked light, perspective,
inconsistent geometry, repeating seams, false normals, transparent-edge halos,
and culturally or technically rejected motifs. Approve only an explicit role.
An image may be approved as a concept but rejected as displacement, albedo, or
normal data.

Never use a lit concept render directly as albedo. Reconstruct real geometry,
derive clean masks, author tileable/seamless maps, or build relightable PBR
channels in Blender. Verify normal orientation, color space, roughness range,
alpha fringes, and mip behavior in Godot. The final runtime asset requires its
own provenance, technical audit, and fixed-camera visual gate.
