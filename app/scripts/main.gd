extends Node3D

var nimSymbol = preload("res://scenes/vase.tscn")
var UI = preload("res://scenes/UI.tscn")

#var finalScene = preload("res://scenes/finalScene.tscn")
@onready var transition = $transition
@onready var cameraRotationInitial: Vector3 = $Camera3D.rotation

var UI_instance

var vasesRow1Pos = [Vector3(9.7, 3.9, 5.4), Vector3(11.4, 3.9, 4.0), Vector3(12.2, 3.9, 2.5), Vector3(12.6, 3.9, 0.75),
					Vector3(12.6, 3.9, -0.75), Vector3(12.2, 3.9, -2.5), Vector3(11.4, 3.9, -4.0), Vector3(9.7, 3.9, -5.4)]
var vasesRow2Pos = [Vector3(12.1, 3.04, 6.0), Vector3(13.1, 3.04, 4.5), Vector3(13.8, 3.04, 3.1), Vector3(14.4, 3.04, 1.5),
					Vector3(14.5, 3.04, 0.0), Vector3(14.4, 3.04, -1.5), Vector3(13.8, 3.04, -3.1), Vector3(13.1, 3.04, -4.5),
					Vector3(12.1, 3.04, -6.0)]
var vasesRow3Pos = [Vector3(14.9, 2.24, 5.2), Vector3(15.6, 2.24, 3.7), Vector3(16.1, 2.24, 2.3), Vector3(16.3, 2.24, 0.75),
					Vector3(16.3, 2.24, -0.8), Vector3(16.1, 2.24, -2.3), Vector3(15.6, 2.24, -3.7), Vector3(14.9, 2.24, -5.2)]
var vasesRow4Pos = [Vector3(16.1, 1.74, 6.0), Vector3(17.2, 1.74, 4.3), Vector3(17.9, 1.74, 2.9), Vector3(18.0, 1.74, 1.5),
					Vector3(18.0, 1.74, 0.0), Vector3(18.0, 1.74, -1.5), Vector3(17.9, 1.74, -2.9), Vector3(17.2, 1.74, -4.3),
					Vector3(16.1, 1.74, -6.0)]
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

@onready var doorLOrigen = $pilonoTemple.get_node("pilono/pilonoDL").position
@onready var doorROrigen = $pilonoTemple.get_node("pilono/pilonoDR").position
var doorLopen = Vector3(0.0, 0.0, 0.0)
var doorRopen = Vector3(0.0, 0.0, 0.0)

# Called when the node enters the scene tree for the first time.
func _ready() -> void:
	EventBus.SymbolSelected.connect(_symbolSelected)
	EventBus.SymbolsPlayerDelete.connect(_symbolsPlayerDelete)
	EventBus.RandomButton.connect(_randomButton)
	
	EventBus.Reset.connect(_reset)
	EventBus.Quit.connect(_quit)
	
	EventBus.GuardianAnimationFinished.connect(_guardianAnimationFinished)
	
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
			$symbols.add_child(nimSymbol_instance)
			symbolCount+=1

func _symbolSelected(symbol):
	if($symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo/fatuo")).emitting == true):
		var buttonState = false
		symbol.set_meta("selected",!symbol.get_meta("selected"))
		$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission = Color(0.0,1.0,0.0,1.0)
		$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_intensity = 0.20
		$symbols.get_node(NodePath(str(symbol.get_name()) + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_enabled = ! $symbols.get_node(NodePath(symbol.get_name() + "/Area3D/vaseFatuo")).get_surface_override_material(0).emission_enabled
		for item in $symbols.get_children():
			if (!item.get_meta("row") == symbol.get_meta("row")):
				if(item.get_meta("selected")):
					item.set_meta("selected",false)
					item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
			if(item.get_meta("selected")):
				buttonState = true
		deleteButton.disabled = !buttonState
		
func _symbolsPlayerDelete(button):
	deleteButton.disabled = true
	get_tree().get_root().set_disable_input(true)
	for item in $symbols.get_children():
		if(item.get_meta("selected")):
			item.set_meta("selected", false)
			item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
			item.get_node("Area3D/vaseFatuo/fatuo").lifetime = 1.0
			item.get_node("Area3D/vaseFatuo/fatuo").emitting = false
			var row = item.get_meta("row")
			symbolsInEachRow[row].erase(int(str(item.get_name())))
			symbolsForRows[row] = symbolsForRows[row] - 1
	var endGame = true
	print("user")
	print(symbolsInEachRow)
	for item in $symbols.get_children():
		if(item.get_node("Area3D/vaseFatuo/fatuo").emitting):
			endGame = false
	if(endGame):
		_end_game("playerWin")
	else:
		$timerPlay.start()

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
					$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission = Color(1.0,0.0,0.0,1.0)
					$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_intensity = 0.20
					$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = true
					$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").lifetime = 1.0
					$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").emitting = false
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
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission = Color(0.5,0.0,0.0,1.0)
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = true
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").lifetime = 1.0
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").emitting = false
			symbolsToDelete.append(symbolPath)
		symbolsInEachRow[row] = symbolsInEachRow[row].slice(randomSymbols)
		symbolsForRows[row] = symbolsForRows[row] - randomSymbols
		#_symbolsDelete(symbolsToDelete,1)
	
	print("play")
	print(symbolsInEachRow)
	
	var endGame = true
	
	for item in $symbols.get_children():
		if(item.get_node("Area3D/vaseFatuo/fatuo").emitting):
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
	
	#Cerrar puertas del templo
	if ($pilonoTemple.get_node("pilono/pilonoDL").position != doorLOrigen):
		var tweenDoorsOrigin = create_tween()
		tweenDoorsOrigin.set_parallel(true)
		tweenDoorsOrigin.tween_property($pilonoTemple.get_node("pilono/pilonoDL"), "position", doorLOrigen, 1.0)
		tweenDoorsOrigin.tween_property($pilonoTemple.get_node("pilono/pilonoDR"), "position", doorROrigen, 1.0)
		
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
		item.get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
		item.get_node("Area3D/vaseFatuo/fatuo").lifetime = 0.1
		item.get_node("Area3D/vaseFatuo/fatuo").emitting = false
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
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").emitting = true
			$symbols.get_node(symbolPath).get_node("Area3D/vaseFatuo/fatuo").lifetime = 4.5
	
	var safe = 0
	for item in symbolsForRows.size():
		safe = safe ^ symbolsForRows[item]
	print("safe ",safe)
	
	print("reset")
	print(symbolsInEachRow)
	
func _quit():
	get_tree().quit()

func _on_timer_play_timeout() -> void:
	if($symbols.get_children().size() > 0):
		_play()

func _on_timer_symbols_off_timeout(end) -> void:
	if(end):
		_end_game("playerLose")
	_symbolsEmittingOff(symbolsToDelete)
	$timerSymbolsOff.disconnect("timeout", _on_timer_symbols_off_timeout)  #Pasa varias veces. Desconectar para evitar error "Signal is already connected.."

func _symbolsEmittingOff(symbolsOff):
	for i in symbolsOff.size():
		$symbols.get_node(symbolsOff[i]).get_node("Area3D/vaseFatuo").get_surface_override_material(0).emission_enabled = false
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
	var pilonoDL = $pilonoTemple.get_node("pilono/pilonoDL")
	var pilonoDR = $pilonoTemple.get_node("pilono/pilonoDR")
	var tweenCameraEntry = create_tween()
	#tweenEntry.set_parallel(false)
	tweenCameraEntry.set_trans(Tween.TRANS_CIRC).set_ease(Tween.EASE_OUT) 
	tweenCameraEntry.tween_property($Camera3D, "position", cameraEntry, 2.0)
	tweenCameraEntry.finished.connect( func():
		var tweenDoors = create_tween()
		tweenDoors.set_parallel(true)
		tweenDoors.tween_property(pilonoDL, "position", doorLopen, 2.0)
		tweenDoors.tween_property(pilonoDR, "position", doorRopen, 2.0)
		tweenCameraEntry.set_trans(Tween.TRANS_LINEAR).set_ease(Tween.EASE_IN) 
		tweenDoors.chain().tween_property($Camera3D, "position", cameraEntryGo,3.0)
		transition.play("fade_out")
		)

func _on_transition_animation_finished(anim_name: StringName) -> void:
	transition.seek(0, true)
	SceneManager.go_to_finalScene()
