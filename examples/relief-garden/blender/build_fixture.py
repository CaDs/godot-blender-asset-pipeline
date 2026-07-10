"""Self-contained Blender build for the brief-to-scene mechanical fixture."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import bpy


HERE = Path(__file__).resolve().parent
EXAMPLE = HERE.parent
CONCEPT = EXAMPLE / "concept" / "fixture.png"
OUT = EXAMPLE / "godot" / "generated" / "relief_fixture.glb"
REPORT = EXAMPLE / "godot" / "generated" / "relief_fixture.build.json"


def clear() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.images):
        for item in list(datablocks):
            if item.users == 0:
                datablocks.remove(item)


def material(name: str, color: tuple[float, float, float, float], roughness: float, metallic: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = color
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    # A procedural bump makes the GLB/runtime material contract inspectable
    # without bundling third-party textures.
    noise = mat.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 4.0
    bump = mat.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.04
    mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    mat.node_tree.links.new(bump.outputs["Normal"], node.inputs["Normal"])
    return mat


def bevel(obj, amount=0.035, segments=3) -> None:
    modifier = obj.modifiers.new("AuthoredEdge", "BEVEL")
    modifier.width = amount
    modifier.segments = segments
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.select_set(False)


def cube(name, location, scale, mat, collision=False):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (scale[0] * 0.5, scale[1] * 0.5, scale[2] * 0.5)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if not collision:
        obj.data.materials.append(mat)
        bevel(obj, min(scale) * 0.12)
    return obj


def cylinder(name, location, radius, depth, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=(math.pi / 2, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel(obj, 0.025)
    return obj


def tube(name, points, y, radius, mat):
    curve = bpy.data.curves.new(name + "Curve", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, (x, z) in zip(spline.bezier_points, points):
        point.co = (x, y, z)
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    bpy.context.object.name = name
    bpy.context.object.select_set(False)


def main() -> None:
    if not CONCEPT.is_file():
        raise SystemExit(f"missing concept fixture: {CONCEPT}")
    clear()
    reference = bpy.data.images.load(str(CONCEPT), check_existing=True)
    stone = material("Fixture_Stone_PBR", (0.42, 0.46, 0.43, 1.0), 0.78)
    pale = material("Fixture_Carving_PBR", (0.68, 0.73, 0.68, 1.0), 0.62)
    bronze = material("Fixture_Bronze_PBR", (0.22, 0.075, 0.018, 1.0), 0.34, 0.82)

    cube("Relief_Back_LOD0", (0, 0.12, 1.4), (3.2, 0.28, 3.2), stone)
    cube("Relief_Inset_LOD0", (0, -0.06, 1.4), (2.82, 0.16, 2.82), stone)
    for x, z, sx, sz in ((0, 0.06, 2.98, 0.12), (0, 2.74, 2.98, 0.12), (-1.43, 1.4, 0.12, 2.58), (1.43, 1.4, 0.12, 2.58)):
        cube(f"Frame_{x}_{z}_LOD0", (x, -0.18, z), (sx, 0.12, sz), pale)
    cylinder("Rising_Disc_LOD0", (0, -0.25, 1.48), 0.62, 0.12, bronze, 64)
    for index, z in enumerate((0.74, 0.56, 0.38)):
        points = [(-0.84 + step * 0.21, z + math.sin(step * 1.25 + index) * 0.035) for step in range(9)]
        tube(f"Wave_{index}_LOD0", points, -0.34, 0.052, pale)
    for side in (-1, 1):
        points = [(side * 0.95, 0.24), (side * 1.18, 0.82), (side * 1.05, 1.62), (side * 0.68, 2.42)]
        tube(f"Protective_Arc_{side}_LOD0", points, -0.35, 0.065, pale)
    cube("Relief-colonly", (0, 0.14, 1.4), (3.2, 0.18, 3.2), stone, collision=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    triangles = 0
    meshes = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            triangles += len(obj.data.loop_triangles)
            meshes += 1
    payload = {
        "schema_version": 1,
        "asset_id": "relief_fixture",
        "concept_path": str(CONCEPT.relative_to(EXAMPLE)),
        "concept_sha256": hashlib.sha256(CONCEPT.read_bytes()).hexdigest(),
        "concept_dimensions": list(reference.size),
        "intake": "concept traced into independent relightable geometry",
        "triangles_including_collision": triangles,
        "mesh_objects": meshes,
        "materials": ["Fixture_Stone_PBR", "Fixture_Carving_PBR", "Fixture_Bronze_PBR"],
        "output": str(OUT.relative_to(EXAMPLE)),
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
    }
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
