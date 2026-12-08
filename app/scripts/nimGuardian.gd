extends Node3D

func _on_animation_player_animation_finished(anim_name: StringName) -> void:
	EventBus.GuardianAnimationFinished.emit(anim_name)
