extends SceneTree
## Project test runner (Task 14, 2026-12-17). Runs every `test_*` function of
## every `res://tests/game/test_*.gd` file against the real scenes and exits
## with code 1 if any check fails.
##
## From the repository root:
##   <godot> --headless --path app -s res://tests/run_tests.gd
## Optional filter (file name part):  ... -s res://tests/run_tests.gd -- solver
##
## Also read the log for engine "ERROR" lines: the runner cannot see them.

const TEST_DIR := "res://tests/game/"


func _initialize() -> void:
	_run_all.call_deferred()


func _run_all() -> void:
	var filter := ""
	if OS.get_cmdline_user_args().size() > 0:
		filter = OS.get_cmdline_user_args()[0]
	var files: Array[String] = []
	for f in DirAccess.get_files_at(TEST_DIR):
		if f.begins_with("test_") and f.ends_with(".gd") and (filter.is_empty() or f.contains(filter)):
			files.append(f)
	files.sort()
	# The tests tap and change settings: never in the real file. One file per
	# process, so groups of tests can run at the same time.
	var settings := root.get_node("Settings")
	settings.path = "user://test_settings_%d.cfg" % OS.get_process_id()
	settings.load_settings()
	var passed := 0
	var failed: Array[String] = []
	var started := Time.get_ticks_msec()
	for f in files:
		var suite = load(TEST_DIR + f).new()
		suite.tree = self
		for m in suite.get_method_list():
			var name: String = m["name"]
			if not name.begins_with("test_"):
				continue
			suite.failures.clear()
			var t0 := Time.get_ticks_msec()
			await suite.call(name)
			var secs := (Time.get_ticks_msec() - t0) / 1000.0
			if suite.failures.is_empty():
				passed += 1
				print("PASS  %s :: %s  (%.1f s)" % [f, name, secs])
			else:
				failed.append("%s :: %s" % [f, name])
				print("FAIL  %s :: %s  (%.1f s)" % [f, name, secs])
				for msg in suite.failures:
					print("      - ", msg)
	print("\n%d passed, %d failed, %.0f s" % [passed, failed.size(), (Time.get_ticks_msec() - started) / 1000.0])
	for name in failed:
		print("FAILED: ", name)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(settings.path))
	quit(1 if failed.size() > 0 else 0)
