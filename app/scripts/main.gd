extends Node3D

var nimSymbol = preload("res://scenes/vase.tscn")
var UI = preload("res://scenes/UI.tscn")

#var finalScene = preload("res://scenes/finalScene.tscn")
@onready var transition = $transition
@onready var cameraRotationInitial: Vector3 = $Camera3D.rotation

var UI_instance

var vasesRow1Pos = [Vector3(10.2, 3.85, 5.7), Vector3(11.4, 3.85, 4.0), Vector3(12.0, 3.85, 2.5), Vector3(12.5, 3.85, 0.78),
					Vector3(12.5, 3.85, -0.78), Vector3(12.0, 3.85, -2.5), Vector3(11.4, 3.85, -4.0), Vector3(10.2, 3.85, -5.7)]
var vasesRow2Pos = [Vector3(11.0, 2.87, 6.5), Vector3(12.2, 2.87, 4.87), Vector3(13.0, 2.87, 3.25), Vector3(13.5, 2.87, 1.62),
					Vector3(13.5, 2.87, 0.0), Vector3(13.5, 2.87, -1.62), Vector3(13.0, 2.87, -3.25), Vector3(12.2, 2.87, -4.87),
					Vector3(11.0, 2.87, -6.5)]
var vasesRow3Pos = [Vector3(13.0, 1.88, 5.7), Vector3(13.8, 1.88, 4.0), Vector3(14.4, 1.88, 2.32), Vector3(14.6, 1.88, 0.78),
					Vector3(14.6, 1.88, -0.78), Vector3(14.4, 1.88, -2.32), Vector3(13.8, 1.88, -4.0), Vector3(13.0, 1.88, -5.7)]
var vasesRow4Pos = [Vector3(13.6, 0.85, 6.5), Vector3(14.4, 0.85, 4.87), Vector3(15.2, 0.85, 3.25), Vector3(15.6, 0.85, 1.62),
					Vector3(15.6, 0.85, 0.0), Vector3(15.6, 0.85, -1.62), Vector3(15.2, 0.85, -3.25), Vector3(14.4, 0.85, -4.87),
					Vector3(13.6, 0.85, -6.5)]
var vasesRowPos = [vasesRow1Pos,vasesRow2Pos,vasesRow3Pos,vasesRow4Pos]

var vasesMaxByRow = [8,9,8,9]

var symbolsOrdered = []
var symbolsForRows = []
var symbolsInEachRow = []
var symbolsToDelete = []

var resetButton
var deleteButton
var randomButton 

var resultLabel
var quitButton
var settingButton

var rng = RandomNumberGenerator.new()

var cameraOrigin = Vector3(71.0, 14.0, 0.0)
#var cameraGuardian = Vector3(25.0, 10.5, 0.0)
var cameraGuardian = Vector3(32.0, 12.0, 0.0)
var cameraEntry = Vector3(43.4, 9.2, 0.0)
var cameraEntryGo = Vector3(31.0, 7.5, 0.0)

@onready var doorLOrigen = $temple.get_node("temple/templeDL").position
@onready var doorROrigen = $temple.get_node("temple/templeDR").position
var doorLopen = Vector3(0.0, 0.0, 0.0)
var doorRopen = Vector3(0.0, 0.0, 0.0)

# Called when the node enters the scene tree for the first time.
func _ready() -> void:
	EventBus.SymbolSelected.connect(_symbolSelected)
	EventBus.SymbolsPlayerDelete.connect(_symbolsPlayerDelete)
	
	EventBus.Reset.connect(_reset)
	
	# Option A (Task 8, 2026-12-17): listen to the Guardian's AnimationPlayer directly,
	# so re-exporting guardian.tscn from Blender cannot break the win sequence.
	$guardian.get_node("nimGuardian/AnimationPlayer").animation_finished.connect(_guardianAnimationFinished)
	
	UI_instance = UI.instantiate()
	resetButton = UI_instance.get_node("HBoxContainer/resetButton")
	deleteButton = UI_instance.get_node("HBoxContainer/deleteButton")
	randomButton = UI_instance.get_node("HBoxContainer/randomButton")
	resultLabel = UI_instance.get_node("resultLabel")
	quitButton = UI_instance.get_node("quitButton")
	settingButton = UI_instance.get_node("settingButton")
	
	$CanvasLayer.add_child(UI_instance)
	
	_addVases()
	_reset()
	Audio.play_music(Audio.GAME_MUSIC)

func _addVases():
	var isymbol = 1
	var symbolsInRow = []
	var nimSymbol_instance
	var symbolCount = 1
	
	for i in vasesMaxByRow.size():
		for item in vasesMaxByRow[i]:
			nimSymbol_instance = nimSymbol.instantiate()
			symbolsInRow.append(item * i + 1)
			nimSymbol_instance.position = vasesRowPos[i][item]
			nimSymbol_instance.rotation.y = randf_range(0.0, TAU)
			nimSymbol_instance.set_name(str(symbolCount))
			nimSymbol_instance.set_meta("row",i)
			nimSymbol_instance.set_meta("selected",false)
			if nimSymbol_instance.has_method("set_outline_enabled"):
				nimSymbol_instance.set_outline_enabled(false)
			$symbols.add_child(nimSymbol_instance)
			symbolCount+=1

func _symbolSelected(symbol) -> void:
	if symbol.is_lit():
		Audio.play("selectVase")
		var buttonState := false
		var new_selected: bool = !symbol.get_meta("selected")
		symbol.set_meta("selected", new_selected)
		symbol.set_outline_enabled(new_selected)

		for item in $symbols.get_children():
			if item.get_meta("row") != symbol.get_meta("row"):
				if item.get_meta("selected"):
					item.set_meta("selected", false)
					item.set_outline_enabled(false)
			if item.get_meta("selected"):
				buttonState = true

		deleteButton.disabled = !buttonState

func _symbolsPlayerDelete(button):
	deleteButton.disabled = true
	_set_input_locked(true)
	Audio.play("deleteVase")
	var lastPutOut: Node = null
	for item in $symbols.get_children():
		if(item.get_meta("selected")):
			lastPutOut = item
			item.set_meta("selected", false)
			if item.has_method("set_outline_enabled"):
				item.set_outline_enabled(false)
			item.set_lit(false)
			var row = item.get_meta("row")
			symbolsInEachRow[row].erase(int(str(item.get_name())))
			symbolsForRows[row] = symbolsForRows[row] - 1
	var endGame = true
	for item in $symbols.get_children():
		if(item.is_lit()):
			endGame = false
	if(endGame):
		# B22 (2026-12-17): start the Guardian only once the last fire is fully out.
		# All the vessels of this move fade together, so waiting for one is enough.
		# Input stays disabled meanwhile (set above; _end_game() enables it again).
		if lastPutOut != null and lastPutOut.has_signal("fire_out"):
			await lastPutOut.fire_out
		Audio.stop_music()  # silence until the final scene (user, 2026-12-29)
		Audio.play("victory")
		_end_game("playerWin")
	else:
		$timerPlay.start()

@export var solver_outline_material: Material

func _play():
	var safe = 0
	for item in symbolsForRows.size():
		safe = safe ^ symbolsForRows[item]
	var ind = 0
	var isSafe = false
	symbolsToDelete.clear()
	if(safe > 0):
		while (!isSafe and ind <= symbolsForRows.size()-1):
			safe = 0
			for isymbol in symbolsForRows.size():
				if isymbol != ind:
					safe = safe ^ symbolsForRows[isymbol]
			if(safe < symbolsForRows[ind]):
				isSafe = true
				for i in (symbolsForRows[ind] - safe):
					var symbolPath = NodePath(str(symbolsInEachRow[ind][i]))
					var target_node = $symbols.get_node(symbolPath)
					target_node.set_meta("selected", false)
					if target_node.has_method("set_outline_enabled"):
						target_node.set_outline_enabled(true, solver_outline_material)
					target_node.set_lit(false)
					symbolsToDelete.append(symbolPath)
				symbolsInEachRow[ind] = symbolsInEachRow[ind].slice(symbolsForRows[ind] - safe)
				symbolsForRows[ind] = safe
			else:
				ind += 1
		
	else:
		var noEmptyRow = false
		var row
		var randomSymbols
		while(!noEmptyRow):
			row = rng.randi_range(0,symbolsInEachRow.size()-1)
			noEmptyRow = !symbolsInEachRow[row].is_empty()
		randomSymbols = rng.randi_range(1,symbolsInEachRow[row].size())
		for i in randomSymbols:
			var symbolPath = NodePath(str(symbolsInEachRow[row][i]))
			var target_node = $symbols.get_node(symbolPath)
			target_node.set_meta("selected", false)
			if target_node.has_method("set_outline_enabled"):
				target_node.set_outline_enabled(true, solver_outline_material)
			target_node.set_lit(false)
			symbolsToDelete.append(symbolPath)
		symbolsInEachRow[row] = symbolsInEachRow[row].slice(randomSymbols)
		symbolsForRows[row] = symbolsForRows[row] - randomSymbols

	# Same sounds as the player's move (user decision, Task 21, 2026-12-27).
	Audio.play("selectVase")
	Audio.play("deleteVase")

	var endGame = true
	
	for item in $symbols.get_children():
		if(item.is_lit()):
			endGame = false
	# B14: one-shot connection, released automatically after the timeout.
	$timerSymbolsOff.timeout.connect(_on_timer_symbols_off_timeout.bind(endGame), CONNECT_ONE_SHOT)
	#deshabilitar emitting de los items elegidos por el nimGuardian
	$timerSymbolsOff.start()

func _end_game(c):
	# B5 (Task 12, 2026-12-17): input stays disabled during the end sequence, so a
	# reset cannot overlap it. Loss: enabled again when playerLose ends
	# (_guardianAnimationFinished). Win: enabled again by SceneManager when the
	# final scene starts.
	deleteButton.disabled = true
	var guardianAnimation = ""
	if(c != "playerWin"):
		resultLabel.text = "YOU\nLOSE"  # translated by the label (locale/es.po)
		#resultLabel.visible = true
		guardianAnimation = "playerLose"
	else:
		resultLabel.text = "YOU\nWIN"
		#resultLabel.visible = true
		guardianAnimation = "playerWin"
	_activeGuardianAnimation(guardianAnimation)

## Taps on or off for the whole game (root viewport flag). Exit, reset and settings (Task 18) show it:
## lit when a tap works, dark while taps are ignored (user decision, Task 16,
## 2026-12-19). Locked from the player's move until the solver's fires are out,
## and during the end sequence.
func _set_input_locked(locked: bool) -> void:
	get_tree().get_root().set_disable_input(locked)
	resetButton.disabled = locked
	quitButton.disabled = locked
	settingButton.disabled = locked
	resetButton.modulate = Color.WHITE  # a press cut short by the lock leaves no dark tint
	quitButton.modulate = Color.WHITE
	settingButton.modulate = Color.WHITE

func _reset():
	resultLabel.visible = false
	deleteButton.disabled = true
	symbolsForRows.clear()
	symbolsInEachRow.clear()
	symbolsToDelete.clear()
	symbolsOrdered.clear()
	
	$guardian.get_node("nimGuardian/AnimationPlayer").stop()
	Audio.stop("playerLose")  # the laugh is longer than its animation
	
	#Cerrar puertas del templo
	if ($temple.get_node("temple/templeDL").position != doorLOrigen):
		var tweenDoorsOrigin = create_tween()
		tweenDoorsOrigin.set_parallel(true)
		tweenDoorsOrigin.tween_property($temple.get_node("temple/templeDL"), "position", doorLOrigen, 1.0)
		tweenDoorsOrigin.tween_property($temple.get_node("temple/templeDR"), "position", doorROrigen, 1.0)
		
	#Camara a posicion original
	if($Camera3D.position != cameraOrigin):
		var tweenCamera = create_tween()
		tweenCamera.set_parallel(true)
		tweenCamera.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN_OUT) # Add easing for a smoother effect
		tweenCamera.tween_property($Camera3D, "position", cameraOrigin, 0.5) # Animate over 0.5 second
		tweenCamera.tween_property($Camera3D, "rotation:y", cameraRotationInitial.y, 0.5)
		tweenCamera.play()
	
	for i in 4:
		symbolsInEachRow.append([])
	
	for item in $symbols.get_children():
		item.set_meta("selected", false)
		if item.has_method("set_outline_enabled"):
			item.set_outline_enabled(false)
		item.set_lit(false, false)
	if(randomButton.button_pressed):
		var addName = [0,8,17,25]
		for irow in 4:      #nRows = 4
			if(irow == 0 || irow == 2):
				symbolsOrdered = [1,2,3,4,5,6,7,8]
			else:
				symbolsOrdered = [1,2,3,4,5,6,7,8,9]
			symbolsOrdered.shuffle()
			var nrand = rng.randi_range(1,symbolsOrdered.size())
			symbolsForRows.append(nrand)
			for i in nrand:
				symbolsInEachRow[irow].append((symbolsOrdered[i] + addName[irow]))
	else:
		symbolsForRows = [2,3,6,7]
		symbolsInEachRow[0] = [4,5]
		symbolsInEachRow[1] = [12,13,14]
		symbolsInEachRow[2] = [19,20,21,22,23,24]
		symbolsInEachRow[3] = [27,28,29,30,31,32,33]
		
	for item in symbolsInEachRow.size():
		for i in symbolsInEachRow[item].size():
			var symbolPath = NodePath(str(symbolsInEachRow[item][i]))
			$symbols.get_node(symbolPath).set_lit(true)

	

func _on_timer_play_timeout() -> void:
	# B12: the solver only plays while a vessel is lit (its random move would
	# loop forever on an empty board).
	if symbolsForRows.any(func(n): return n > 0):
		_play()

func _on_timer_symbols_off_timeout(end) -> void:
	if(end):
		_end_game("playerLose")
	_symbolsEmittingOff(symbolsToDelete, end)

func _symbolsEmittingOff(symbolsOff, end: bool) -> void:
	for i in symbolsOff.size():
		var target_node := $symbols.get_node_or_null(symbolsOff[i])
		if target_node != null and target_node.has_method("set_outline_enabled"):
			target_node.set_outline_enabled(false)
	if not end:
		_set_input_locked(false)
	
func _activeGuardianAnimation(p):
	var tweenCamera = create_tween()
	tweenCamera.set_parallel(true)
	tweenCamera.set_trans(Tween.TRANS_CIRC).set_ease(Tween.EASE_OUT) 
	tweenCamera.tween_property($Camera3D, "position", cameraGuardian, 1.0)
	tweenCamera.tween_property($Camera3D, "rotation:y", $Camera3D.rotation.y + deg_to_rad(0.55), 1.0)
	tweenCamera.connect("finished", func():
		Audio.play(p)
		if(p=='playerWin'):
			$guardian.get_node("nimGuardian/AnimationPlayer").play("playerWin")
		else:
			$guardian.get_node("nimGuardian/AnimationPlayer").play("playerLose")
	)
	tweenCamera.play()
	
func _guardianAnimationFinished(animationName):
	if(animationName != "playerWin"):
		_set_input_locked(false)  # loss: reset and quit work again (B5)
	else:
		_tweendoors()
	

## The doors move for as long as their sound lasts (user decision, Task 21,
## 2026-12-27); then the camera goes in. The fade to black covers both.
const CAMERA_ENTRY_S := 3.0

func _tweendoors():
	var doors_s: float = Audio.length("templeDoors")
	doorLopen = doorLOrigen + Vector3(0.0, 0.0,0.3)
	doorRopen = doorROrigen + Vector3(0.0, 0.0,-0.3)
	var doorL = $temple.get_node("temple/templeDL")
	var doorR = $temple.get_node("temple/templeDR")
	var tweenCameraEntry = create_tween()
	#tweenEntry.set_parallel(false)
	tweenCameraEntry.set_trans(Tween.TRANS_CIRC).set_ease(Tween.EASE_OUT) 
	tweenCameraEntry.tween_property($Camera3D, "position", cameraEntry, 2.0)
	tweenCameraEntry.finished.connect( func():
		Audio.play("templeDoors")
		var tweenDoors = create_tween()
		tweenDoors.set_parallel(true)
		tweenDoors.tween_property(doorL, "position", doorLopen, doors_s)
		tweenDoors.tween_property(doorR, "position", doorRopen, doors_s)
		tweenCameraEntry.set_trans(Tween.TRANS_LINEAR).set_ease(Tween.EASE_IN) 
		tweenDoors.chain().tween_property($Camera3D, "position", cameraEntryGo, CAMERA_ENTRY_S)
		var fade_s: float = transition.get_animation("fade_out").length
		transition.play("fade_out", -1, fade_s / (doors_s + CAMERA_ENTRY_S))
		)

func _on_transition_animation_finished(anim_name: StringName) -> void:
	transition.seek(0, true)
	SceneManager.go_to_finalScene()
