extends SceneTree

const RULES = preload("res://scripts/input_rules.gd")
var failures: int = 0

func _initialize() -> void:
    call_deferred("run")

func verify(condition: bool, message: String) -> void:
    if not condition:
        failures += 1
        printerr("FAIL: ", message)
    else:
        print("PASS: ", message)

func run() -> void:
    verify(ProjectSettings.get_setting("rendering/renderer/rendering_method") == "gl_compatibility", "Compatibility configured")
    RULES.install()
    RULES.install()
    for action in RULES.KEYS:
        verify(InputMap.has_action(action), "input " + action)
        verify(InputMap.action_get_events(action).size() == 2, "keyboard/controller mapping is idempotent: " + action)
    var scene := load("res://scenes/foundation.tscn") as PackedScene
    verify(scene != null, "foundation scene loads")
    if scene != null:
        var node := scene.instantiate()
        root.add_child(node)
        await process_frame
        verify(node.is_inside_tree(), "foundation scene enters tree")
        node.queue_free()
    print("LAST_ORBIT_SMOKE failures=", failures)
    quit(1 if failures else 0)
