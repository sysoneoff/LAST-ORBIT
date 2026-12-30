extends RefCounted

const KEYS = {"move_forward": KEY_W, "move_back": KEY_S, "move_left": KEY_A, "move_right": KEY_D, "jump": KEY_SPACE, "interact": KEY_E, "pause_menu": KEY_ESCAPE}
const BUTTONS = {"jump": JOY_BUTTON_A, "interact": JOY_BUTTON_X, "pause_menu": JOY_BUTTON_START}
const AXES = {"move_forward": [JOY_AXIS_LEFT_Y, -1.0], "move_back": [JOY_AXIS_LEFT_Y, 1.0], "move_left": [JOY_AXIS_LEFT_X, -1.0], "move_right": [JOY_AXIS_LEFT_X, 1.0]}

static func install() -> void:
    for action in KEYS:
        if InputMap.has_action(action):
            continue
        InputMap.add_action(action, 0.25)
        var key := InputEventKey.new()
        key.physical_keycode = KEYS[action]
        InputMap.action_add_event(action, key)
        if BUTTONS.has(action):
            var button := InputEventJoypadButton.new()
            button.button_index = BUTTONS[action]
            InputMap.action_add_event(action, button)
        if AXES.has(action):
            var motion := InputEventJoypadMotion.new()
            motion.axis = AXES[action][0]
            motion.axis_value = AXES[action][1]
            InputMap.action_add_event(action, motion)
