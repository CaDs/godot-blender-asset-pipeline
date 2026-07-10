"""Deterministic clean-sheet Blender build for round 001 of my-scene."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import bpy


RUN = Path(__file__).resolve().parents[1]
OUT = RUN / "godot" / "generated" / "dawn_tram_stop.glb"
REPORT = RUN / "reports" / "dawn_tram_stop.build.json"
SEED = 20260711


def clear() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for item in list(collection):
            if item.users == 0:
                collection.remove(item)


def material(name, color, roughness, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = color
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    if emission:
        node.inputs["Emission Color"].default_value = emission[0]
        node.inputs["Emission Strength"].default_value = emission[1]
    return mat


def bevel(obj, amount=0.025, segments=3):
    modifier = obj.modifiers.new("Machined_Edges", "BEVEL")
    modifier.width = amount
    modifier.segments = segments
    modifier.limit_method = "ANGLE"
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.select_set(False)


def box(name, pos, size, mat, rot=(0, 0, 0), collision=False):
    bpy.ops.mesh.primitive_cube_add(location=pos, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.scale = tuple(value * 0.5 for value in size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if not collision:
        bevel(obj, max(0.012, min(size) * 0.10))
    return obj


def cylinder(name, pos, radius, depth, mat, rot=(0, 0, 0), vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=pos, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel(obj, min(0.025, radius * 0.20))
    return obj


def main() -> None:
    clear()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"

    graphite = material("Painted_Graphite_PBR", (0.045, 0.067, 0.083, 1), 0.32, 0.74)
    faded_teal = material("Weathered_Teal_PBR", (0.055, 0.20, 0.23, 1), 0.44, 0.58)
    pale_metal = material("Brushed_Aluminum_PBR", (0.42, 0.48, 0.50, 1), 0.28, 0.86)
    seat_vinyl = material("Seat_Vinyl_PBR", (0.14, 0.19, 0.20, 1), 0.48, 0.18)
    amber = material("Warm_Transit_Emission", (0.95, 0.38, 0.055, 1), 0.30, 0.10, ((1.0, 0.20, 0.025, 1), 4.2))
    cyan = material("Cool_Info_Emission", (0.05, 0.42, 0.66, 1), 0.28, 0.14, ((0.02, 0.30, 0.85, 1), 3.0))
    rubber = material("Rubber_Edge_PBR", (0.025, 0.028, 0.032, 1), 0.82, 0.0)

    # Cantilevered roof: fascia, recessed glowing soffit, ribs, and a deliberate drainage lip.
    box("Shelter_Roof_LOD0", (0, 0, 4.52), (8.8, 3.65, 0.30), graphite)
    box("Shelter_Teal_Fascia_LOD0", (0, 1.67, 4.35), (8.6, 0.16, 0.20), faded_teal)
    box("Shelter_Underside_LOD0", (0, 0.05, 4.30), (7.9, 2.65, 0.07), pale_metal)
    for x in (-3.55, -1.75, 0, 1.75, 3.55):
        box(f"Roof_Rib_{x:+.2f}_LOD0", (x, -0.05, 4.15), (0.10, 2.70, 0.12), pale_metal)
    for x in (-4.10, 4.10):
        box(f"Roof_Drainage_Lip_{x:+.1f}_LOD0", (x, 0.0, 4.20), (0.12, 3.10, 0.22), rubber)

    # Back wall has physical panels, inset seams, and warm light boxes rather than a flat backdrop.
    box("Back_Wall_Core_LOD0", (0, 1.38, 2.33), (8.15, 0.20, 2.65), graphite)
    for x in (-3.35, -1.12, 1.12, 3.35):
        box(f"Back_Wall_Panel_{x:+.2f}_LOD0", (x, 1.24, 2.32), (1.88, 0.10, 2.30), faded_teal)
        box(f"Panel_Seam_{x:+.2f}_LOD0", (x + 0.94, 1.14, 2.30), (0.035, 0.06, 2.16), rubber)
    box("Glow_Band_LOD0", (0, 1.54, 2.17), (7.30, 0.065, 0.16), amber)
    box("Route_Display_Frame_LOD0", (-2.45, 1.08, 3.75), (2.35, 0.16, 0.93), pale_metal)
    box("Route_Display_LOD0", (-2.45, 1.15, 3.69), (2.13, 0.055, 0.68), cyan)
    for x in (-3.23, -2.72, -2.17, -1.62):
        box(f"Route_Tick_{x:+.2f}_LOD0", (x, 1.15, 3.65), (0.035, 0.02, 0.34), amber)

    # A real bench with slats, legs, armrest, and visible contact shadows.
    for z in (0.75, 0.55, 0.35):
        box(f"Bench_Slat_{z:.2f}_LOD0", (1.05, z, 3.00 + (z - 0.55) * 0.45), (2.55, 0.42, 0.08), seat_vinyl)
    for x in (0.05, 2.05):
        box(f"Bench_Leg_{x:.2f}_LOD0", (x, 0.16, 2.95), (0.10, 0.12, 0.80), pale_metal)
        box(f"Bench_Foot_{x:.2f}_LOD0", (x, 0.00, 2.95), (0.38, 0.30, 0.08), rubber)
    box("Bench_Armrest_LOD0", (2.23, 0.70, 2.99), (0.10, 0.15, 0.72), pale_metal)

    # Signpost is a memorable silhouette cue: offset oval disc under an illuminated cap.
    cylinder("Sign_Pole_LOD0", (3.12, 0.0, 2.22), 0.075, 4.15, pale_metal)
    cylinder("Sign_Base_LOD0", (3.12, 0.0, 0.12), 0.33, 0.10, graphite)
    cylinder("Sign_Disc_LOD0", (3.12, 0.0, 3.28), 0.55, 0.13, cyan, rot=(math.pi / 2, 0, 0), vertices=48)
    cylinder("Sign_Rim_LOD0", (3.12, -0.08, 3.28), 0.64, 0.08, pale_metal, rot=(math.pi / 2, 0, 0), vertices=48)
    box("Sign_Cap_LOD0", (3.12, 0.0, 3.95), (1.55, 0.36, 0.12), amber)

    # A small fare reader and litter bin make the waiting zone functional at player-eye distance.
    box("Fare_Reader_Stem_LOD0", (-3.72, 0.0, 1.18), (0.14, 0.14, 1.65), pale_metal)
    box("Fare_Reader_LOD0", (-3.72, 0.10, 2.08), (0.52, 0.25, 0.60), graphite)
    box("Fare_Reader_Glow_LOD0", (-3.72, 0.00, 2.10), (0.30, 0.02, 0.22), cyan)
    cylinder("Litter_Bin_LOD0", (-0.10, 1.27, 0.48), 0.33, 0.88, graphite)
    cylinder("Litter_Bin_Rim_LOD0", (-0.10, 1.27, 0.95), 0.35, 0.08, pale_metal)

    # Collision is intentionally simpler than render geometry; a runtime StaticBody wraps it.
    box("TramStop_Collision", (0, 1.15, 2.75), (8.2, 2.7, 3.2), graphite, collision=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", use_selection=True, export_apply=True, export_yup=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(RUN / "blender" / "dawn_tram_stop.blend"))

    triangles = 0
    meshes = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.data.calc_loop_triangles()
            triangles += len(obj.data.loop_triangles)
            meshes += 1
    payload = {
        "schema_version": 1,
        "asset_id": "dawn_tram_stop_round_001",
        "seed": SEED,
        "units": "meters",
        "mesh_objects": meshes,
        "triangles_including_collision": triangles,
        "materials": ["Painted_Graphite_PBR", "Weathered_Teal_PBR", "Brushed_Aluminum_PBR", "Seat_Vinyl_PBR", "Warm_Transit_Emission", "Cool_Info_Emission", "Rubber_Edge_PBR"],
        "collision": "TramStop_Collision is a simplified shelter envelope; Godot creates a matching StaticBody3D.",
        "lod_strategy": "Round 1 contains LOD0 only. Future distance meshes will reduce roof ribs, bench slats, and signage while retaining roof and sign-disc silhouette.",
        "dimensions_meters": [8.8, 3.65, 4.67],
        "output": str(OUT.relative_to(RUN)),
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest()
    }
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
