extends Node3D

const SEED := 20260711

var capture_dir := ""
var camera: Camera3D
var sun: DirectionalLight3D
var environment: Environment
var platform_lights: Array[OmniLight3D] = []
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	print("CMDLINE_USER_ARGS " + JSON.stringify(OS.get_cmdline_user_args()))
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture-dir="):
			capture_dir = arg.trim_prefix("--capture-dir=")
	rng.seed = SEED
	_build_world()
	print("CAPTURE_DIR " + capture_dir)
	if not capture_dir.is_empty():
		_capture_all.call_deferred()


func _material(color: Color, roughness: float, metallic := 0.0, emission := Color(0, 0, 0, 1)) -> StandardMaterial3D:
	var result := StandardMaterial3D.new()
	result.albedo_color = color
	result.roughness = roughness
	result.metallic = metallic
	if emission.get_luminance() > 0.01:
		result.emission_enabled = true
		result.emission = emission
		result.emission_energy_multiplier = 2.6
	return result


func _box(label: String, position: Vector3, size: Vector3, material: Material, rotation := Vector3.ZERO) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = position
	node.rotation = rotation
	node.material_override = material
	add_child(node)
	return node


func _cylinder(label: String, position: Vector3, radius: float, height: float, material: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius * 0.88
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 20
	node.mesh = mesh
	node.position = position
	node.material_override = material
	add_child(node)
	return node


func _plane(label: String, position: Vector3, size: Vector2, material: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	var mesh := PlaneMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.position = position
	node.material_override = material
	add_child(node)
	return node


func _add_static_collision(position: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.name = "TramStop_StaticBody3D"
	body.position = position
	var shape := CollisionShape3D.new()
	var box_shape := BoxShape3D.new()
	box_shape.size = size
	shape.shape = box_shape
	body.add_child(shape)
	add_child(body)


func _build_world() -> void:
	var wet_asphalt := _material(Color("16242c"), 0.19, 0.26)
	var dry_concrete := _material(Color("26333b"), 0.66, 0.14)
	var warning_yellow := _material(Color("d49b30"), 0.37, 0.36)
	var rail_metal := _material(Color("25343f"), 0.22, 0.88)
	var sleeper := _material(Color("111b21"), 0.74, 0.12)
	var distant := _material(Color("263944"), 0.80, 0.08)
	var wet_teal := _material(Color("0f4b55"), 0.27, 0.56)
	var amber := _material(Color("f18b2d"), 0.27, 0.12, Color("ff5e18"))
	var cyan := _material(Color("2f9fc4"), 0.25, 0.28, Color("147ca8"))
	var rain_material := _material(Color(0.42, 0.72, 0.88, 0.38), 0.08, 0.0)
	rain_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rain_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var puddle_material := _material(Color(0.08, 0.20, 0.28, 0.48), 0.06, 0.58)
	puddle_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA

	environment = Environment.new()
	environment.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_material := ProceduralSkyMaterial.new()
	sky_material.sky_top_color = Color("0c1830")
	sky_material.sky_horizon_color = Color("809bb0")
	sky_material.ground_bottom_color = Color("071018")
	sky_material.ground_horizon_color = Color("233743")
	sky.sky_material = sky_material
	environment.sky = sky
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	environment.ambient_light_energy = 0.48
	environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	environment.glow_enabled = true
	environment.glow_intensity = 0.78
	environment.glow_strength = 0.92
	environment.fog_enabled = true
	environment.fog_light_color = Color("546c80")
	environment.fog_light_energy = 0.72
	environment.fog_density = 0.012
	var world := WorldEnvironment.new()
	world.environment = environment
	add_child(world)

	sun = DirectionalLight3D.new()
	sun.name = "DawnKey"
	sun.rotation_degrees = Vector3(-32.0, -52.0, 0.0)
	sun.light_color = Color("9fc0dd")
	sun.light_energy = 0.68
	sun.shadow_enabled = true
	add_child(sun)

	# Broad world: road, deep rail trench, layered viaduct, and restrained skyline.
	_box("WetPlatform", Vector3(0, -0.16, 1.9), Vector3(13.5, 7.3, 0.32), wet_asphalt)
	_box("PlatformApron", Vector3(0, -0.04, -1.84), Vector3(13.5, 0.58, 0.14), dry_concrete)
	_box("TactileSafetyEdge", Vector3(0, -0.01, -2.17), Vector3(13.4, 0.34, 0.08), warning_yellow)
	for x in range(-14, 15, 2):
		_box("Tactile_%02d" % (x + 14), Vector3(x * 0.45, 0.025, -2.17), Vector3(0.24, 0.30, 0.035), wet_asphalt)
	for z in [-3.15, -4.55]:
		_box("Rail_%s" % str(z), Vector3(0, -0.19, z), Vector3(24.0, 0.10, 0.09), rail_metal)
	for x in range(-10, 11):
		_box("Sleeper_%02d" % (x + 10), Vector3(x * 0.92, -0.28, -3.85), Vector3(0.13, 2.1, 0.11), sleeper)
	_box("Drain_Channel", Vector3(-5.58, -0.08, 1.9), Vector3(0.15, 6.35, 0.07), rail_metal)
	for x in [-5.0, -2.1, 1.4, 4.8]:
		_box("DrainGrate_%s" % str(x), Vector3(x, -0.035, -0.92), Vector3(0.62, 0.22, 0.025), rail_metal)

	# Imported authored shelter remains the focus; its collision uses a separate simple runtime body.
	var shelter_scene: PackedScene = load("res://generated/dawn_tram_stop.glb")
	if shelter_scene == null:
		push_error("dawn_tram_stop.glb failed to load")
		return
	var shelter := shelter_scene.instantiate()
	shelter.name = "Imported_Dawn_Tram_Stop"
	shelter.position = Vector3(0, 0.0, 0.65)
	add_child(shelter)
	_add_static_collision(Vector3(0, 1.30, 2.65), Vector3(8.2, 3.0, 3.2))

	# Utility mast, cables, and far viaduct give scale and a navigable line of travel.
	for x in [-7.5, 7.5]:
		_cylinder("CatenaryMast_%s" % str(x), Vector3(x, 0.0, -3.85), 0.12, 6.2, rail_metal)
		_box("CatenaryArm_%s" % str(x), Vector3(x, 0.0, 5.75), Vector3(0.12, 3.6, 0.10), rail_metal)
	_box("CatenaryCable", Vector3(0, 0.0, 5.48), Vector3(17.0, 0.035, 0.035), rail_metal)
	_box("FarViaduct", Vector3(0, 20.0, -1.05), Vector3(30.0, 0.82, 0.48), distant)
	for x in [-11.0, -5.5, 0.0, 5.5, 11.0]:
		_box("ViaductPier_%s" % str(x), Vector3(x, 20.0, -3.5), Vector3(0.8, 0.8, 5.9), distant)
	for i in range(22):
		var x := rng.randf_range(-15.0, 15.0)
		var z := rng.randf_range(-17.0, -9.0)
		var h := rng.randf_range(2.2, 7.4)
		_box("Skyline_%02d" % i, Vector3(x, z, h * 0.5 - 0.1), Vector3(rng.randf_range(0.8, 2.0), rng.randf_range(0.8, 2.2), h), distant)
		if i % 3 == 0:
			_box("SkylineWindow_%02d" % i, Vector3(x, z - 0.43, h * 0.68), Vector3(0.35, 0.03, 0.22), cyan)

	# Irregular puddles deliberately break the platform plane without using a baked wetness texture.
	for i in range(15):
		var puddle := _plane("Puddle_%02d" % i, Vector3(rng.randf_range(-5.6, 5.6), rng.randf_range(-1.05, 4.4), 0.012), Vector2(rng.randf_range(0.35, 1.7), rng.randf_range(0.14, 0.65)), puddle_material)
		puddle.rotation.y = rng.randf_range(-0.8, 0.8)
	# Sparse rain streaks are real transparent geometry, intentionally concentrated around the waiting zone.
	for i in range(180):
		var drop := _box("Rain_%03d" % i, Vector3(rng.randf_range(-10.0, 10.0), rng.randf_range(-6.0, 7.0), rng.randf_range(1.0, 8.5)), Vector3(0.012, 0.012, rng.randf_range(0.25, 0.65)), rain_material)
		drop.rotation_degrees = Vector3(-12.0, 0.0, 0.0)

	for x in [-3.4, 0.0, 3.4]:
		var practical := OmniLight3D.new()
		practical.name = "ShelterPractical_%s" % str(x)
		practical.position = Vector3(x, 2.0, 4.05)
		practical.light_color = Color("ff7a2e")
		practical.light_energy = 2.4
		practical.omni_range = 5.1
		practical.shadow_enabled = true
		add_child(practical)
		platform_lights.append(practical)

	camera = Camera3D.new()
	camera.name = "FixedEvidenceCamera"
	camera.current = true
	add_child(camera)


func _set_view(kind: String) -> void:
	match kind:
		"context":
			camera.position = Vector3(11.7, 13.4, 8.6)
			camera.fov = 53.0
			camera.look_at_from_position(camera.position, Vector3(0.0, 0.2, 2.4), Vector3.UP)
		"approach":
			camera.position = Vector3(0.0, 9.8, 3.2)
			camera.fov = 49.0
			camera.look_at_from_position(camera.position, Vector3(0.0, 0.4, 2.65), Vector3.UP)
		_:
			camera.position = Vector3(-3.1, 4.0, 1.7)
			camera.fov = 55.0
			camera.look_at_from_position(camera.position, Vector3(-0.4, 0.2, 3.35), Vector3.UP)


func _set_lighting(hardest: bool) -> void:
	if hardest:
		sun.light_energy = 0.20
		sun.light_color = Color("557a91")
		environment.ambient_light_energy = 0.18
		environment.fog_density = 0.028
		for light in platform_lights:
			light.light_energy = 3.8
	else:
		sun.light_energy = 0.68
		sun.light_color = Color("9fc0dd")
		environment.ambient_light_energy = 0.48
		environment.fog_density = 0.012
		for light in platform_lights:
			light.light_energy = 2.4


func _capture(name: String, view: String, hardest: bool) -> void:
	print("CAPTURE_START " + name)
	_set_view(view)
	_set_lighting(hardest)
	for settle in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	var result := image.save_png(capture_dir.path_join(name + ".png"))
	print("CAPTURE_RESULT " + name + " " + str(image.get_width()) + "x" + str(image.get_height()) + " err=" + str(result))
	if result != OK:
		push_error("Failed to save " + name + ".png")


func _capture_all() -> void:
	DirAccess.make_dir_recursive_absolute(capture_dir)
	# Hardest first for all frozen cameras, then the neutral material check.
	await _capture("context-hardest", "context", true)
	await _capture("approach-hardest", "approach", true)
	await _capture("detail-hardest", "detail", true)
	await _capture("context-neutral", "context", false)
	await _capture("approach-neutral", "approach", false)
	await _capture("detail-neutral", "detail", false)
	get_tree().quit()
