extends Node3D

const SEED := 20260711

var capture_dir := ""
var camera: Camera3D
var sun: DirectionalLight3D
var environment: Environment
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture-dir="):
			capture_dir = arg.trim_prefix("--capture-dir=")
	rng.seed = SEED
	_build_world()
	if capture_dir.is_empty():
		return
	_capture_all.call_deferred()


func _material(color: Color, roughness: float, metallic := 0.0) -> StandardMaterial3D:
	var result := StandardMaterial3D.new()
	result.albedo_color = color
	result.roughness = roughness
	result.metallic = metallic
	return result


func _box(label: String, position: Vector3, size: Vector3, material: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = position
	node.material_override = material
	add_child(node)
	return node


func _cylinder(label: String, position: Vector3, radius: float, height: float, material: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius * 0.82
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 24
	node.mesh = mesh
	node.position = position
	node.material_override = material
	add_child(node)
	return node


func _build_world() -> void:
	var stone := _material(Color("68716b"), 0.82)
	var dark_stone := _material(Color("303936"), 0.9)
	var soil := _material(Color("29352d"), 0.94)
	var leaf := _material(Color("4f7358"), 0.76)
	var bronze := _material(Color("6a3214"), 0.34, 0.78)

	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("496779")
	sky_material.sky_horizon_color = Color("c0a483")
	sky_material.ground_bottom_color = Color("1f2c29")
	sky_material.ground_horizon_color = Color("657068")
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 0.72
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.ssao_enabled = true
	environment.ssao_radius = 2.0
	environment.ssao_intensity = 1.7
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)

	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, -28.0, 0.0)
	sun.light_color = Color("ffd5aa")
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	add_child(sun)

	_box("Ground", Vector3(0, -0.25, 0), Vector3(30, 0.5, 25), soil)
	_box("Foundation", Vector3(0, 0.15, -2.2), Vector3(8.6, 0.8, 5.8), stone)
	_box("UpperPlinth", Vector3(0, 0.68, -2.25), Vector3(7.4, 0.28, 4.8), dark_stone)
	for index in 5:
		_box("ApproachStep_%02d" % index, Vector3(0, -0.02 + index * 0.14, 1.6 - index * 0.54), Vector3(4.4 - index * 0.18, 0.24, 0.62), stone)
	for x in [-3.15, 3.15]:
		_cylinder("GardenPier", Vector3(x, 2.35, -2.5), 0.34, 3.5, stone)
		_box("PierCap", Vector3(x, 4.14, -2.5), Vector3(0.92, 0.18, 0.92), bronze)
	_box("RearShadowWall", Vector3(0, 2.4, -4.35), Vector3(7.2, 4.1, 0.42), dark_stone)

	var relief_scene: PackedScene = load("res://generated/relief_fixture.glb")
	if relief_scene == null:
		push_error("generated relief fixture failed to load")
		return
	var relief := relief_scene.instantiate()
	relief.name = "ConceptDerivedRelief"
	relief.position = Vector3(0, 1.18, -4.05)
	relief.scale = Vector3.ONE * 1.12
	add_child(relief)

	# Deterministic sculptural garden clusters provide real depth cues around the
	# imported asset without relying on external content.
	for index in 18:
		var side := -1.0 if index % 2 == 0 else 1.0
		var x := side * rng.randf_range(5.2, 12.2)
		var z := rng.randf_range(-8.0, 7.0)
		var height := rng.randf_range(2.4, 5.8)
		_cylinder("GardenTrunk_%02d" % index, Vector3(x, height * 0.5, z), rng.randf_range(0.16, 0.28), height, dark_stone)
		var crown := MeshInstance3D.new()
		crown.name = "GardenCrown_%02d" % index
		var sphere := SphereMesh.new()
		sphere.radius = rng.randf_range(0.9, 1.65)
		sphere.height = sphere.radius * rng.randf_range(1.5, 2.1)
		crown.mesh = sphere
		crown.position = Vector3(x, height + sphere.radius * 0.5, z)
		crown.material_override = leaf
		add_child(crown)

	camera = Camera3D.new()
	camera.name = "EvidenceCamera"
	camera.fov = 52.0
	camera.current = true
	add_child(camera)


func _set_view(kind: String) -> void:
	match kind:
		"context":
			camera.position = Vector3(12.8, 8.2, 15.8)
			camera.fov = 57.0
			camera.look_at_from_position(camera.position, Vector3(0, 2.0, -2.7), Vector3.UP)
		"approach":
			camera.position = Vector3(0.0, 3.7, 7.8)
			camera.fov = 52.0
			camera.look_at_from_position(camera.position, Vector3(0, 2.2, -3.0), Vector3.UP)
		_:
			camera.position = Vector3(0.22, 2.45, -0.18)
			camera.fov = 46.0
			camera.look_at_from_position(camera.position, Vector3(0, 2.65, -4.0), Vector3.UP)


func _set_lighting(hardest: bool) -> void:
	if hardest:
		sun.light_energy = 0.42
		sun.light_color = Color("aebcc3")
		environment.ambient_light_energy = 0.34
	else:
		sun.light_energy = 1.25
		sun.light_color = Color("ffd5aa")
		environment.ambient_light_energy = 0.72


func _capture_all() -> void:
	DirAccess.make_dir_recursive_absolute(capture_dir)
	var sequence := [
		["context", "context", false],
		["approach", "approach", false],
		["detail", "detail", false],
		["hardest", "detail", true],
		["neutral", "detail", false],
	]
	for entry in sequence:
		_set_view(entry[1])
		_set_lighting(entry[2])
		for settle in 8:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		var target := capture_dir.path_join(entry[0] + ".png")
		var error := image.save_png(target)
		if error != OK:
			push_error("failed to save capture: " + target)
	get_tree().quit()
