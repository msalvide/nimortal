extends Node
## Music and sounds (Task 21, 2026-12-27). Autoload: it outlives the scenes, so
## a sound or a music fade is not cut when the scene changes.
## Buses "Music" and "Sounds" (default_bus_layout.tres); their volumes belong to
## Settings. Sources and licences of the files: audio_sources/README.md.

const GAME_MUSIC := preload("res://audio/backgroundMusic.ogg")
const FINAL_MUSIC := preload("res://audio/finalSceneMusic.ogg")
## At -3.0 and -1.7 dB both measure the same (-13.4 LUFS); the final one gets
## 15 % more, as it sounded softer on the phone (user, 2026-12-29).
const GAME_MUSIC_DB := -3.0
const FINAL_MUSIC_DB := -0.5

## playerWin / playerLose have the names of the Guardian's animations.
const SOUNDS := {
	"selectVase": preload("res://audio/selectVase.wav"),
	"deleteVase": preload("res://audio/deleteVase.wav"),
	"buttonsUI": preload("res://audio/buttonsUI.wav"),
	"reset": preload("res://audio/reset.wav"),
	"victory": preload("res://audio/victory.wav"),
	"playerWin": preload("res://audio/playerWin.wav"),
	"playerLose": preload("res://audio/playerLose.wav"),
	"templeDoors": preload("res://audio/templeDoors.wav"),
}
const MUSIC_FADE_S := 1.0
const SILENT_DB := -60.0

var _players := {}
var _music: AudioStreamPlayer
var _fade: Tween


func _ready() -> void:
	_music = _add_player("music", null, &"Music")
	for id in SOUNDS:
		_players[id] = _add_player(id, SOUNDS[id], &"Sounds")
	_players["selectVase"].volume_linear = 0.75  # user, 2026-12-27: 25 % lower


func play(id: String) -> void:
	_players[id].play()


## Length of a sound in seconds.
func length(id: String) -> float:
	return SOUNDS[id].get_length()


func stop(id: String) -> void:
	_players[id].stop()


## Loops the track. The one playing before fades out first; asking for the
## track that is already playing changes nothing.
func play_music(track: AudioStreamOggVorbis) -> void:
	if _music.stream == track and _fade == null:
		return
	if _fade:
		_fade.kill()
	_fade = create_tween()
	if _music.playing:
		_fade.tween_property(_music, "volume_db", SILENT_DB, MUSIC_FADE_S)
	_fade.tween_callback(_start_music.bind(track))


## Silence at once. The track is forgotten, so play_music() can start it again.
func stop_music() -> void:
	if _fade:
		_fade.kill()
		_fade = null
	_music.stop()
	_music.stream = null


func _start_music(track: AudioStreamOggVorbis) -> void:
	_fade = null
	track.loop = true
	_music.stream = track
	_music.volume_db = GAME_MUSIC_DB if track == GAME_MUSIC else FINAL_MUSIC_DB
	_music.play()


func _add_player(id: String, stream: AudioStream, bus: StringName) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.name = id
	p.stream = stream
	p.bus = bus
	add_child(p)
	return p
