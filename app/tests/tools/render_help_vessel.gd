extends SceneTree
## Task 20 (2026-12-24): picture of a lit, selected vessel with a transparent
## background for the Help page "How to play" (images/help/vessel_selected.png).
## Not a test: a tool, run windowed (a headless run draws nothing):
##   <godot> --path app -s res://tests/tools/render_help_vessel.gd

const OUT := "res://images/help/vessel_selected.png"
const SIZE := Vector2i(360, 720)

func _initialize() -> void:
	var vp := SubViewport.new()
	vp.size = SIZE
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var vase: Node3D = load("res://scenes/vase.tscn").instantiate()
	vp.add_child(vase)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 3.3                       # vertical extent in metres: vessel and flame
	cam.position = Vector3(0, 0.6, 6)
	vp.add_child(cam)
	cam.current = true
	await process_frame
	vase.set_lit(true, false)
	vase.set_outline_enabled(true)
	for i in 60:                         # let the flame shader run a little
		await process_frame
	var img := vp.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT))
	print("WROTE ", OUT, " ", img.get_size())
	quit()
