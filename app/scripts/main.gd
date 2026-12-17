extends Node3D

var nimSymbol = preload("res://scenes/vase.tscn")
var UI = preload("res://scenes/UI.tscn")

#var finalScene = preload("res://scenes/finalScene.tscn")
@onready var transition = $transition
@onready var cameraRotationInitial: Vector3 = $Camera3D.rotation

var UI_instance

var vasesRow1Pos = [Vector3(10.2, 3.73, 5.7), Vector3(11.4, 3.73, 4.0), Vector3(12.0, 3.73, 2.5), Vector3(12.5, 3.73, 0.78),
					Vector3(12.5, 3.73, -0.78), Vector3(12.0, 3.73, -2.5), Vector3(11.4, 3.73, -4.0), Vector3(10.2, 3.73, -5.7)]
var vasesRow2Pos = [Vector3(11.0, 2.76, 6.5), Vector3(12.2, 2.75, 4.87), Vector3(13.0, 2.75, 3.25), Vector3(13.5, 2.75, 1.62),
					Vector3(13.5, 2.75, 0.0), Vector3(13.5, 2.75, -1.62), Vector3(13.0, 2.75, -3.25), Vector3(12.2, 2.75, -4.87),
					Vector3(11.0, 2.75, -6.5)]
var vasesRow3Pos = [Vector3(13.0, 1.76, 5.7), Vector3(13.8, 1.76, 4.0), Vector3(14.4, 1.76, 2.32), Vector3(14.6, 1.76, 0.78),
					Vector3(14.6, 1.76, -0.78), Vector3(14.4, 1.76, -2.32), Vector3(13.8, 1.76, -4.0), Vector3(13.0, 1.76, -5.7)]
var vasesRow4Pos = [Vector3(13.6, 0.73, 6.5), Vector3(14.4, 0.73, 4.87), Vector3(15.2, 0.73, 3.25), Vector3(15.6, 0.73, 1.62),
					Vector3(15.6, 0.73, 0.0), Vector3(15.6, 0.73, -1.62), Vector3(15.2, 0.73, -3.25), Vector3(14.4, 0.73, -4.87),
					Vector3(13.6, 0.73, -6.5)]
var vasesRowPos = [vasesRow1Pos,vasesRow2Pos,vasesRow3Pos,vasesRow4Pos]

var vasesMaxByRow = [8,9,8,9]

var symbolsOrdered = []
var symbolsForRows = []
var symbolsInEachRow = []
var symbolsToDelete = []

var nRows = 4

var resetButton
var moveLabel
var deleteButton
var randomButton 
var randomButtonActive = false

var resultLabel
var quitButton

var light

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

var _selected_symbol: Variant = null

# Called when the node enters the scene tree for the first time.
func _ready() -> void:
	EventBus.SymbolSelected.connect(_symbolSelected)
	EventBus.SymbolsPlayerDelete.connect(_symbolsPlayerDelete)
	EventBus.RandomButton.connect(_randomButton)
	
	EventBus.Reset.connect(_reset)
	
	# Option A (Task 8, 2026-12-17): listen to the Guardian's AnimationPlayer directly,
	# so re-exporting guardian.tscn from Blender cannot break the win sequence.
	$guardian.get_node("nimGuardian/AnimationPlayer").animation_finished.connect(_guardianAnimationFinished)
	
	UI_instance = UI.instantiate()
	resetButton = UI_instance.get_node("HBoxContainer/resetButton")
	#moveLabel = UI_instance.get_node("HBoxContainer").get_node("moveLabel")
	deleteButton = UI_instance.get_node("HBoxContainer/deleteButton")
	randomButton = UI_instance.get_node("HBoxContainer/randomButton")
	resultLabel = UI_instance.get_node("resultLabel")
	quitButton = UI_instance.get_node("quitButton")
	
	$CanvasLayer.add_child(UI_instance)
	
	_addVases()
	_reset()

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

#func _symbolSelected(symbol):
	#if(symbol.is_lit()):
		#var buttonState = false
		#symbol.set_meta("selected",!symbol.get_meta("selected"))
		#$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission = Color(0.0,1.0,0.0,1.0)
		#$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_intensity = 0.20
		#$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_enabled = ! $symbols.get_node(NodePath(symbol.get_name() + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_enabled
		#for item in $symbols.get_children():
			#if (!item.get_meta("row") == symbol.get_meta("row")):
				#if(item.get_meta("selected")):
					#item.set_meta("selected",false)
					#item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
			#if(item.get_meta("selected")):
				#buttonState = true
		#deleteButton.disabled = !buttonState
		
#func _symbolSelected(symbol) -> void:
	#if symbol.is_lit():
		#var buttonState := false
		#var new_selected: bool = !symbol.get_meta("selected")
		#symbol.set_meta("selected", new_selected)
		#symbol.set_outline_enabled(new_selected)
#
		#for item in $symbols.get_children():
			#if item.get_meta("row") != symbol.get_meta("row"):
				#if item.get_meta("selected"):
					#item.set_meta("selected", false)
					#item.set_outline_enabled(false)
			#if item.get_meta("selected"):
				#buttonState = true
#
		#deleteButton.disabled = !buttonState

func _symbolSelected(symbol) -> void:
	if symbol.is_lit():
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

func _resolve_vase_node(symbol: Variant) -> Node:
	# Caso A: 'symbol' ya es el nodo 'vase' (Node3D)
	if symbol is Node:
		return symbol
	# Caso B: 'symbol' es un dato/id/recurso y el nodo tiene una propiedad o método que lo identifica
	for vase in get_tree().get_nodes_in_group("vases"):
		if vase.get("symbol") == symbol:
			return vase
	return null


func _symbolsPlayerDelete(button):
	deleteButton.disabled = true
	get_tree().get_root().set_disable_input(true)
	var lastPutOut: Node = null
	for item in $symbols.get_children():
		if(item.get_meta("selected")):
			lastPutOut = item
			item.set_meta("selected", false)
			if item.has_method("set_outline_enabled"):
				item.set_outline_enabled(false)
			item.set_meta("locked_out", true) # Bloquea reactivación/selección en esta partida
			#item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
			item.set_lit(false)
			var row = item.get_meta("row")
			symbolsInEachRow[row].erase(int(str(item.get_name())))
			symbolsForRows[row] = symbolsForRows[row] - 1
	var endGame = true
	print("user")
	print(symbolsInEachRow)
	for item in $symbols.get_children():
		if(item.is_lit()):
			endGame = false
	if(endGame):
		# B22 (2026-12-17): start the Guardian only once the last fire is fully out.
		# All the vessels of this move fade together, so waiting for one is enough.
		# Input stays disabled meanwhile (set above; _end_game() enables it again).
		if lastPutOut != null and lastPutOut.has_signal("fire_out"):
			await lastPutOut.fire_out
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
				if(!isymbol == ind):
					safe = safe ^ symbolsForRows[isymbol]
			if(safe < symbolsForRows[ind]):
				isSafe = true
				for i in (symbolsForRows[ind] - safe):
					var symbolPath = NodePath(str(symbolsInEachRow[ind][i]))
					var target_node = $symbols.get_node(symbolPath)
					target_node.set_meta("selected", false)
					target_node.set_meta("locked_out", true)
					if target_node.has_method("set_outline_enabled"):
						target_node.set_outline_enabled(true, solver_outline_material)
					target_node.set_lit(false)
					symbolsToDelete.append(symbolPath)
					#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission = Color(1.0,0.0,0.0,1.0)
					#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_intensity = 0.20
					#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = true
					#$symbols.get_node(symbolPath).set_lit(false)
					#symbolsToDelete.append(symbolPath)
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
			#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission = Color(1.0,0.0,0.0,1.0)  # same red as the winning move (decision 2026-12-08)
			#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_intensity = 0.20  # B17
			#$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = true
			#$symbols.get_node(symbolPath).set_lit(false)
			var target_node = $symbols.get_node(symbolPath)
			target_node.set_meta("selected", false)
			target_node.set_meta("locked_out", true)
			if target_node.has_method("set_outline_enabled"):
				target_node.set_outline_enabled(true, solver_outline_material)
			target_node.set_lit(false)
			symbolsToDelete.append(symbolPath)
		symbolsInEachRow[row] = symbolsInEachRow[row].slice(randomSymbols)
		symbolsForRows[row] = symbolsForRows[row] - randomSymbols
		#_symbolsDelete(symbolsToDelete,1)
	
	print("play")
	print(symbolsInEachRow)
	
	var endGame = true
	
	for item in $symbols.get_children():
		if(item.is_lit()):
			endGame = false
	#if(endGame):
	#	_end_game(1)
	#else:
	#	timer2.start()
	$timerSymbolsOff.timeout.connect(_on_timer_symbols_off_timeout.bind(endGame))
	#deshabilitar emitting de los items elegidos por el nimGuardian
	$timerSymbolsOff.start()

func _end_game(c):
	get_tree().get_root().set_disable_input(false)
	deleteButton.disabled = true
	var guardianAnimation = ""
	if(c != "playerWin"):
		resultLabel.text = "YOU \nLOSE"
		#resultLabel.visible = true
		guardianAnimation = "playerLose"
	else:
		resultLabel.text = "YOU \nWIN"
		#resultLabel.visible = true
		guardianAnimation = "playerWin"
	_activeGuardianAnimation(guardianAnimation)

func _reset():
	resultLabel.visible = false
	deleteButton.disabled = true
	symbolsForRows.clear()
	symbolsInEachRow.clear()
	symbolsToDelete.clear()
	symbolsOrdered.clear()
	
	$guardian.get_node("nimGuardian/AnimationPlayer").stop()
	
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
		if item.has_meta("locked_out"):
			item.set_meta("locked_out", false)
		if item.has_method("set_outline_enabled"):
			item.set_outline_enabled(false)
		#item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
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
	
	var safe = 0
	for item in symbolsForRows.size():
		safe = safe ^ symbolsForRows[item]
	print("safe ",safe)
	
	print("reset")
	print(symbolsInEachRow)
	

func _on_timer_play_timeout() -> void:
	if($symbols.get_children().size() > 0):
		_play()

func _on_timer_symbols_off_timeout(end) -> void:
	if(end):
		_end_game("playerLose")
	_symbolsEmittingOff(symbolsToDelete)
	$timerSymbolsOff.disconnect("timeout", _on_timer_symbols_off_timeout)  #Pasa varias veces. Desconectar para evitar error "Signal is already connected.."

func _symbolsEmittingOff(symbolsOff) -> void:
	for i in symbolsOff.size():
		var target_node := $symbols.get_node_or_null(symbolsOff[i])
		if target_node != null and target_node.has_method("set_outline_enabled"):
			target_node.set_outline_enabled(false)
		#$symbols.get_node(symbolsOff[i]).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
	get_tree().get_root().set_disable_input(false)
	
func _activeGuardianAnimation(p):
	var tweenCamera = create_tween()
	tweenCamera.set_parallel(true)
	tweenCamera.set_trans(Tween.TRANS_CIRC).set_ease(Tween.EASE_OUT) 
	tweenCamera.tween_property($Camera3D, "position", cameraGuardian, 1.0)
	tweenCamera.tween_property($Camera3D, "rotation:y", $Camera3D.rotation.y + deg_to_rad(0.55), 1.0)
	tweenCamera.connect("finished", func():
		if(p=='playerWin'):
			$guardian.get_node("nimGuardian/AnimationPlayer").play("playerWin")
		else:
			$guardian.get_node("nimGuardian/AnimationPlayer").play("playerLose")
	)
	tweenCamera.play()
	
func _randomButton(button):
	randomButtonActive = !randomButtonActive
	
func _guardianAnimationFinished(animationName):
	print('ANIMATION NAME ',animationName )
	if(animationName != "playerWin"):
		pass
	else:
		_tweendoors()
	

func _tweendoors():
	doorLopen = doorLOrigen + Vector3(0.0, 0.0,0.3)
	doorRopen = doorROrigen + Vector3(0.0, 0.0,-0.3)
	var doorL = $temple.get_node("temple/templeDL")
	var doorR = $temple.get_node("temple/templeDR")
	var tweenCameraEntry = create_tween()
	#tweenEntry.set_parallel(false)
	tweenCameraEntry.set_trans(Tween.TRANS_CIRC).set_ease(Tween.EASE_OUT) 
	tweenCameraEntry.tween_property($Camera3D, "position", cameraEntry, 2.0)
	tweenCameraEntry.finished.connect( func():
		var tweenDoors = create_tween()
		tweenDoors.set_parallel(true)
		tweenDoors.tween_property(doorL, "position", doorLopen, 2.0)
		tweenDoors.tween_property(doorR, "position", doorRopen, 2.0)
		tweenCameraEntry.set_trans(Tween.TRANS_LINEAR).set_ease(Tween.EASE_IN) 
		tweenDoors.chain().tween_property($Camera3D, "position", cameraEntryGo,3.0)
		transition.play("fade_out")
		)

func _on_transition_animation_finished(anim_name: StringName) -> void:
	transition.seek(0, true)
	SceneManager.go_to_finalScene()
