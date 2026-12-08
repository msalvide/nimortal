extends Node3D

func _on_area_3d_input_event(camera: Node, event: InputEvent, event_position: Vector3, normal: Vector3, shape_idx: int) -> void:
	if event is InputEventMouseButton:
		print('click')
		if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
			EventBus.SymbolSelected.emit(self)
