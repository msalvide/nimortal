extends Node

# Instancias de las escenas
var main_instance: Node
var finalScene_instance: Node

# Escena actualmente en el árbol
var current_scene: Node

func _ready():
	# Inicializamos current_scene con la escena principal al arrancar
	current_scene = get_tree().current_scene

func go_to_main():
	if current_scene == main_instance:
		return  # Ya estamos en main

	# Cargar instancia si no existe aún
	if not main_instance:
		main_instance = load("res://scenes/main.tscn").instantiate()

	# Quitar la escena actual del árbol
	if current_scene and current_scene.get_parent():
		current_scene.get_parent().remove_child(current_scene)

	# Añadir main al árbol
	get_tree().root.add_child(main_instance)
	current_scene = main_instance
	get_tree().current_scene = main_instance  # Importante en Godot 4.3

func go_to_finalScene():
	if current_scene == finalScene_instance:
		return  # Ya estamos en finalScene

	# Cargar instancia si no existe aún
	if not finalScene_instance:
		finalScene_instance = load("res://scenes/finalScene.tscn").instantiate()

	# Quitar la escena actual del árbol
	if current_scene and current_scene.get_parent():
		current_scene.get_parent().remove_child(current_scene)

	# Añadir finalScene al árbol
	get_tree().root.add_child(finalScene_instance)
	current_scene = finalScene_instance
	get_tree().current_scene = finalScene_instance
