extends "res://tests/game_test.gd"
## Solver (Bouton's theory): default board, unsafe → safe, safe → any legal move, B12.

const CAPACITY := [8, 9, 8, 9]


func _board_from_counts(counts: Array) -> Array:
	var rows := []
	for r in 4:
		rows.append(ROW_IDS[r].slice(0, counts[r]))
	return rows


## Runs one solver move with a short timer and returns the counts before it.
func _solver_move(main: Node, counts: Array) -> Array:
	set_board(main, _board_from_counts(counts))
	main.get_node("timerSymbolsOff").wait_time = 0.05
	main._play()
	await wait(0.2)
	return counts


func _check_one_row_reduced(main: Node, before: Array, label: String) -> void:
	var changed := 0
	for r in 4:
		var after: int = main.symbolsForRows[r]
		if after != before[r]:
			changed += 1
			check(after < before[r], "%s: row %d grew (%d → %d)" % [label, r, before[r], after])
	check(changed == 1, "%s: %d rows changed, expected 1 (before %s, after %s)" % [label, changed, before, main.symbolsForRows])
	var expected := []
	for r in main.symbolsInEachRow:
		check(r.size() == main.symbolsForRows[main.symbolsInEachRow.find(r)], "%s: id list and count disagree" % label)
		expected.append_array(r)
	expected.sort()
	check(lit_ids(main) == expected, "%s: lit vessels %s differ from the board %s" % [label, lit_ids(main), expected])
	check(not input_disabled(), "%s: input still disabled after the solver's move" % label)


func test_default_board_is_safe() -> void:
	var main = await load_main()
	check(main.symbolsForRows == [2, 3, 6, 7], "default counts %s, expected [2, 3, 6, 7]" % [main.symbolsForRows])
	check(nim_sum(main.symbolsForRows) == 0, "default board is not safe")
	check(lit_ids(main).size() == 18, "default board has %d lit vessels, expected 18" % lit_ids(main).size())


func test_unsafe_boards_become_safe() -> void:
	var main = await load_main()
	var rng := RandomNumberGenerator.new()
	rng.seed = 14
	var boards := 0
	while boards < 25:
		var counts := []
		for r in 4:
			counts.append(rng.randi_range(0, CAPACITY[r]))
		# Unsafe, and at least two rows (with one row the solver takes it all and the game ends).
		if nim_sum(counts) == 0 or counts.count(0) > 2:
			continue
		boards += 1
		var before = await _solver_move(main, counts)
		check(nim_sum(main.symbolsForRows) == 0, "unsafe %s → %s is not safe" % [before, main.symbolsForRows])
		_check_one_row_reduced(main, before, "unsafe %s" % [before])


func test_safe_boards_get_a_legal_move() -> void:
	var main = await load_main()
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var boards := 0
	while boards < 15:
		var counts := [rng.randi_range(1, 8), rng.randi_range(1, 9), rng.randi_range(1, 8), 0]
		counts[3] = nim_sum(counts)
		if counts[3] == 0 or counts[3] > 9:
			continue
		boards += 1
		var before = await _solver_move(main, counts)
		_check_one_row_reduced(main, before, "safe %s" % [before])


func test_empty_board_gives_no_move() -> void:
	# B12: the solver's turn on an empty board must return instead of looping.
	var main = await load_main()
	set_board(main, [[], [], [], []])
	main._on_timer_play_timeout()
	check(main.symbolsToDelete.is_empty(), "solver moved on an empty board")
	check(main.get_node("timerSymbolsOff").is_stopped(), "solver turn started on an empty board")
