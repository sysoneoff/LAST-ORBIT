extends SceneTree
func _initialize() -> void:
    call_deferred("run")
func run() -> void:
    var failures := 0
    var roles := ["commander","guardian","engineer","explorer","vanguard","planet_sentinel","planet_support","tower_warden","tower_scout"]
    for role in roles:
        var scene = load("res://assets/characters/base/"+role+".glb")
        if not scene is PackedScene:
            printerr("FAIL load ",role)
            failures += 1
            continue
        var model = scene.instantiate()
        root.add_child(model)
        var skeletons = model.find_children("*","Skeleton3D",true,false)
        var meshes = model.find_children("*","MeshInstance3D",true,false)
        if skeletons.size()!=1 or meshes.size()!=1 or skeletons[0].get_bone_count()!=17:
            printerr("FAIL ",role," skeletons=",skeletons.size()," meshes=",meshes.size())
            failures += 1
        else:
            print("PASS ",role," bones=",skeletons[0].get_bone_count()," surfaces=",meshes[0].mesh.get_surface_count())
        model.free()
    print("P03_IMPORT failures=",failures)
    quit(failures)
