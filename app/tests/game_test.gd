extends RefCounted
## Base of the project tests (Task 14): helpers shared by `tests/game/test_*.gd`.

var tree: SceneTree
var failures: Array[String] = []

const ROW_IDS := [[1, 2, 3, 4, 5, 6, 7, 8], [9, 10, 11, 12, 13, 14, 15, 16, 17],
		[18, 19, 20, 21, 22, 23, 24, 25], [26, 27, 28, 29, 30, 31, 32, 33, 34]]


func check(condition: bool, message: String) -> void:
	if not condition:
		failures.append(message)


func wait(seconds: float) -> void:
	await tree.create_timer(seconds).timeout


func scene_manager() -> Node:
	return tree.root.get_node("SceneManager")


func event_bus() -> Node:
	return tree.root.get_node("EventBus")


## Waits until the current scene has the given name and is ready.
func wait_for_scene(scene_name: String, timeout := 10.0) -> Node:
	var t0 := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - t0) / 1000.0 < timeout:
		var cs := tree.current_scene
		if cs != null and cs.name == scene_name and cs.is_node_ready():
			return cs
		await tree.process_frame
	failures.append("scene '%s' not reached within %.0f s" % [scene_name, timeout])
	return null


## Opens a fresh main scene (input enabled, default board).
func load_main() -> Node:
	scene_manager().go_to_main()
	await tree.process_frame
	var main = await wait_for_scene("main")
	await wait(0.5)
	return main


## Puts exactly the given vessel ids alight, one list per code row
## (row 0 next to the temple, row 3 next to the camera).
func set_board(main: Node, rows: Array) -> void:
	for v in main.get_node("symbols").get_children():
		v.set_meta("selected", false)
		v.set_outline_enabled(false)
		v.set_lit(false, false)
	main.symbolsInEachRow = []
	main.symbolsForRows = []
	for r in rows:
		main.symbolsInEachRow.append(r.duplicate())
		main.symbolsForRows.append(r.size())
		for id in r:
			main.get_node("symbols/%d" % id).set_lit(true, false)


func nim_sum(counts: Array) -> int:
	var s := 0
	for n in counts:
		s ^= n
	return s


func lit_ids(main: Node) -> Array:
	var ids := []
	for v in main.get_node("symbols").get_children():
		if v.is_lit():
			ids.append(int(str(v.name)))
	ids.sort()
	return ids


func input_disabled() -> bool:
	return tree.root.is_input_disabled()


func guardian_player(main: Node) -> AnimationPlayer:
	return main.get_node("guardian/nimGuardian/AnimationPlayer")
