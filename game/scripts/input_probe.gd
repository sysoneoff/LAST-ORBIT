extends Control

const RULES = preload("res://scripts/input_rules.gd")
var keyboard_seen: Dictionary = {}
var controller_seen: Dictionary = {}
var summary: Label
var started_at: int

func _ready() -> void:
    RULES.install()
    started_at = Time.get_ticks_msec()
    var background := ColorRect.new()
    background.color = Color("101b30")
    add_child(background)
    background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var center := CenterContainer.new()
    add_child(center)
    center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var box := VBoxContainer.new()
    center.add_child(box)
    var title := Label.new()
    title.text = "LAST ORBIT / P02 INPUT CHECK"
    title.add_theme_font_size_override("font_size", 32)
    box.add_child(title)
    var instruction := Label.new()
    instruction.text = "W A S D • Space • E • Esc\nController: left stick four directions • A • X • Start\nPress each control once, then click Save and exit."
    box.add_child(instruction)
    summary = Label.new()
    box.add_child(summary)
    var save := Button.new()
    save.text = "Save and exit"
    save.focus_mode = Control.FOCUS_NONE
    save.pressed.connect(_save)
    box.add_child(save)
    _refresh()

func _input(event: InputEvent) -> void:
    if not is_instance_valid(summary):
        return
    for action in RULES.KEYS:
        if event.is_action_pressed(action, false):
            if event is InputEventKey:
                keyboard_seen[action] = true
            elif event is InputEventJoypadButton or event is InputEventJoypadMotion:
                controller_seen[action] = true
    _refresh()

func _refresh() -> void:
    var lines: PackedStringArray = []
    for action in RULES.KEYS:
        lines.append("%-16s  Keyboard %s  Controller %s" % [action, "PASS" if keyboard_seen.has(action) else "—", "PASS" if controller_seen.has(action) else "—"])
    summary.text = "\n".join(lines)

func _save() -> void:
    var result := {"os": OS.get_name(), "engine": Engine.get_version_info().string, "adapter": RenderingServer.get_video_adapter_name(), "keyboard_actions":keyboard_seen.keys(), "controller_actions":controller_seen.keys(), "expected_actions":RULES.KEYS.size(), "elapsed_ms":Time.get_ticks_msec()-started_at}
    print(JSON.stringify(result))
    var f := FileAccess.open("user://input-p02.json", FileAccess.WRITE)
    if f == null:
        push_error("Cannot save result")
        return
    f.store_string(JSON.stringify(result,"  "))
    f.close()
    get_tree().quit()
