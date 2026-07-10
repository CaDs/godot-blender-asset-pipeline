extends SceneTree


func _init() -> void:
	var asset_path := "res://generated/dawn_tram_stop.glb"
	var packed: PackedScene = load(asset_path)
	if packed == null:
		push_error("AUDIT_FAIL asset did not load: " + asset_path)
		quit(2)
		return
	var root := packed.instantiate()
	var stack: Array[Node] = [root]
	var meshes := 0
	var triangles := 0
	var materials := {}
	var collision_named := 0
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		if node.name.contains("Collision"):
			collision_named += 1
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
		for child in node.get_children():
			stack.append(child)
	var report := {"asset": asset_path, "mesh_instances": meshes, "triangles": triangles, "materials": materials.keys().size(), "collision_named_meshes": collision_named, "ok": meshes >= 20 and triangles >= 1000 and materials.keys().size() >= 5 and collision_named >= 1}
	print("AUDIT_JSON " + JSON.stringify(report))
	root.free()
	quit(0 if report.ok else 3)
