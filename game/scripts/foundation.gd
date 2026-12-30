extends Control

const INPUT_RULES = preload("res://scripts/input_rules.gd")
const VERSION = "0.1.0-p02"

func _ready() -> void:
    INPUT_RULES.install()
    var build_sha := "local-unversioned"
    if FileAccess.file_exists("res://build.json"):
        var data = JSON.parse_string(FileAccess.get_file_as_string("res://build.json"))
        if data is Dictionary:
            build_sha = str(data.get("commit", build_sha))
    print("LAST_ORBIT_BOOT version=%s sha=%s renderer=%s" % [VERSION, build_sha, RenderingServer.get_current_rendering_method()])
    var panel := ColorRect.new()
    panel.color = Color("101b30")
    add_child(panel)
    panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var center := CenterContainer.new()
    add_child(center)
    center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    var column := VBoxContainer.new()
    center.add_child(column)
    var title := Label.new()
    title.text = "LAST ORBIT"
    title.add_theme_font_size_override("font_size", 56)
    column.add_child(title)
    var subtitle := Label.new()
    subtitle.text = "ENGINE FOUNDATION • %s • %s" % [VERSION, build_sha.left(12)]
    subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    column.add_child(subtitle)
    var status := Label.new()
    status.text = "P02 technical test only — gameplay is not implemented."
    status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
    column.add_child(status)
