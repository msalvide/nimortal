extends Node
## Player settings (Task 19, 2026-12-19), kept in user://settings.cfg between
## launches. Autoload: loaded before the first scene, so the language is set
## before any text is drawn. Task 21 will add the audio values here.
##
## Language (user decisions 2026-12-19): English by default; "" = the device
## language (kept for now, may be removed later). Texts are translated by
## Godot from res://locale/es.po; any other device language shows English.

const LANGUAGES := [["", "Device"], ["en", "English"], ["es", "Español"]]
const DEFAULT_LANGUAGE := "en"
const PATH := "user://settings.cfg"

## Where the settings are kept; the tests point it at a scratch file.
var path := PATH
var language := DEFAULT_LANGUAGE


func _ready() -> void:
	load_settings()


func load_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.load(path)  # a missing file leaves the defaults
	language = cfg.get_value("general", "language", DEFAULT_LANGUAGE)
	_apply_language()


func set_language(code: String) -> void:
	language = code
	_apply_language()
	_save()


func _apply_language() -> void:
	TranslationServer.set_locale(language if language != "" else OS.get_locale())


func _save() -> void:
	var cfg := ConfigFile.new()
	cfg.load(path)  # keep values written by other code
	cfg.set_value("general", "language", language)
	cfg.save(path)
