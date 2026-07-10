extends SceneTree


func _init() -> void:
	var asset_path := "res://generated/relief_fixture.glb"
	var packed: PackedScene = load(asset_path)
	if packed == null:
		push_error("AUDIT_FAIL asset did not load: " + asset_path)
		quit(2)
		return
	var root := packed.instantiate()
	var stack: Array[Node] = [root]
	var meshes := 0
	var triangles := 0
	var collision_nodes := 0
	var materials := {}
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		if node is MeshInstance3D and node.mesh != null:
			meshes += 1
			for surface in node.mesh.get_surface_count():
				var arrays: Array = node.mesh.surface_get_arrays(surface)
				var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
				if indices.size() > 0:
					triangles += indices.size() / 3
				else:
					var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
					triangles += vertices.size() / 3
				var material: Material = node.mesh.surface_get_material(surface)
				if material != null:
					materials[material.resource_name] = true
		if node is CollisionShape3D or node is StaticBody3D:
			collision_nodes += 1
		for child in node.get_children():
			stack.append(child)
	var material_count := materials.keys().size()
	var audit_ok := meshes >= 4 and triangles >= 500 and material_count >= 3 and collision_nodes >= 1
	var report := {
		"asset": asset_path,
		"mesh_instances": meshes,
		"triangles": triangles,
		"materials": material_count,
		"collision_nodes": collision_nodes,
		"ok": audit_ok,
	}
	print("AUDIT_JSON " + JSON.stringify(report))
	root.free()
	quit(0 if audit_ok else 3)
