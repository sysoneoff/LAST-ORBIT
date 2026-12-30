extends Node3D

const WARMUP = 5.0
const DURATION = 30.0
var elapsed := 0.0
var samples: Array[float] = []
var camera: Camera3D
func _ready() -> void:
    var env := WorldEnvironment.new()
    var e := Environment.new()
    e.background_mode = Environment.BG_COLOR
    e.background_color = Color("101c30")
    e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    e.ambient_light_color = Color("b7c8ee")
    e.ambient_light_energy = 0.5
    env.environment = e
    add_child(env)
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-45, -30, 0)
    sun.shadow_enabled = false
    add_child(sun)
    var mesh := SphereMesh.new()
    mesh.radial_segments = 24
    mesh.rings = 12
    var mat := StandardMaterial3D.new()
    mat.albedo_color = Color("368f9d")
    mesh.material = mat
    var rng := RandomNumberGenerator.new()
    rng.seed = 4321
    var instance := MultiMeshInstance3D.new()
    var mm := MultiMesh.new()
    mm.transform_format = MultiMesh.TRANSFORM_3D
    mm.mesh = mesh
    mm.instance_count = 320
    for i in range(mm.instance_count):
        var t := Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * rng.randf_range(0.35,1.25)), Vector3(rng.randf_range(-30,30),rng.randf_range(-2,8),rng.randf_range(-30,30)))
        mm.set_instance_transform(i,t)
    instance.multimesh = mm
    add_child(instance)
    camera = Camera3D.new()
    add_child(camera)
    camera.current = true
    Engine.max_fps = 0
    DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
    if DisplayServer.get_name() == "headless":
        push_error("Benchmark requires actual graphical display")
        get_tree().quit(2)
func _process(delta: float) -> void:
    elapsed += delta
    camera.position = Vector3(44 * cos(elapsed * 0.15), 24, 44 * sin(elapsed * 0.15))
    camera.look_at(Vector3.ZERO, Vector3.UP)
    if elapsed > WARMUP:
        samples.append(delta * 1000.0)
    if elapsed >= WARMUP + DURATION:
        samples.sort()
        var total := 0.0
        for ms in samples:
            total += ms
        var avg := total / maxf(1, samples.size())
        var p95 := samples[clampi(int(ceil(samples.size() * 0.95)) - 1, 0, samples.size()-1)]
        var result := {"benchmark":"P02 synthetic 320 spheres", "engine":Engine.get_version_info().string,"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),"viewport":str(get_viewport().get_visible_rect().size),"samples":samples.size(),"avg_fps":1000.0 / avg,"p95_ms":p95}
        print(JSON.stringify(result))
        var f := FileAccess.open("user://benchmark-p02.json", FileAccess.WRITE)
        if f != null:
            f.store_string(JSON.stringify(result, "  "))
            f.close()
        get_tree().quit()
