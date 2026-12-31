extends Node
## Player settings (Task 19, 2026-12-19), kept in user://settings.cfg between
## launches. Autoload: loaded before the first scene, so the language is set
## before any text is drawn.
##
## Language (user decisions 2026-12-19): English by default; "" = the device
## language (kept for now, may be removed later). Texts are translated by
## Godot from res://locale/es.po; any other device language shows English.

const LANGUAGES := [["", "Device"], ["en", "English"], ["es", "Español"]]
const DEFAULT_LANGUAGE := "en"
## Volume of each audio bus, 0 (off) to 1 (Task 21, 2026-12-27). The music is
## mastered much louder than the sounds, so it starts lower.
const DEFAULT_VOLUMES := {"Music": 0.5, "Sounds": 1.0}
const PATH := "user://settings.cfg"

## Where the settings are kept; the tests point it at a scratch file.
var path := PATH
var language := DEFAULT_LANGUAGE
var volumes := DEFAULT_VOLUMES.duplicate()
## Bought: no ads (Task 27). Written by Store, which asks Google Play at each start.
var ads_removed := false


func _ready() -> void:
	load_settings()


func load_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.load(path)  # a missing file leaves the defaults
	language = cfg.get_value("general", "language", DEFAULT_LANGUAGE)
	ads_removed = cfg.get_value("purchase", "ads_removed", false) == true
	_apply_language()
	for bus in DEFAULT_VOLUMES:
		volumes[bus] = clampf(cfg.get_value("audio", bus, DEFAULT_VOLUMES[bus]), 0.0, 1.0)
		_apply_volume(bus)


func set_volume(bus: String, value: float) -> void:
	volumes[bus] = value
	_apply_volume(bus)
	_save()


func _apply_volume(bus: String) -> void:
	var index := AudioServer.get_bus_index(bus)
	AudioServer.set_bus_volume_linear(index, volumes[bus])
	AudioServer.set_bus_mute(index, volumes[bus] <= 0.0)


func set_ads_removed(removed: bool) -> void:
	ads_removed = removed
	_save()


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
	cfg.set_value("purchase", "ads_removed", ads_removed)
	for bus in volumes:
		cfg.set_value("audio", bus, volumes[bus])
	cfg.save(path)
