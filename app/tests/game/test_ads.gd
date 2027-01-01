extends "res://tests/game_test.gd"
## Ads (Task 26, 2026-12-30): when the full-screen ad is shown. The real ad and
## Google's consent message exist on Android only and are checked on the phone.


## Counts how often it is shown, without any plugin behind it.
class FakeAd extends InterstitialAd:
	var shown := 0
	var destroyed := 0

	func _init() -> void:
		pass

	func show() -> void:
		shown += 1

	func destroy() -> void:
		destroyed += 1


func _ads() -> Node:
	return tree.root.get_node("Ads")


func _start(ad: FakeAd) -> void:
	_ads()._games = 0
	_ads()._moved = false
	_ads()._interstitial = ad


func _reset_button(scene: Node) -> BaseButton:
	return scene.get_node("CanvasLayer").get_child(0).get_node("HBoxContainer/resetButton")


## The player puts out one vessel with the real button, then resets.
func _play_and_reset(main: Node) -> void:
	main._symbolSelected(main.get_node("symbols/4"))
	main.get_node("CanvasLayer").get_child(0).get_node("HBoxContainer/deleteButton").pressed.emit()
	main.get_node("timerPlay").stop()  # the solver's move is not needed here
	main._set_input_locked(false)
	_reset_button(main).pressed.emit()


func test_ad_every_four_played_games() -> void:
	var main = await load_main()
	var ad := FakeAd.new()
	_start(ad)
	for i in 10:
		_reset_button(main).pressed.emit()
	check(ad.shown == 0 and _ads()._games == 0, "resets without a move counted as games: %d" % _ads()._games)
	for i in 3:
		_play_and_reset(main)
	check(ad.shown == 0, "ad shown before the fourth game")
	_reset_button(main).pressed.emit()
	check(ad.shown == 0, "ad shown by a reset without a move")
	_play_and_reset(main)
	check(ad.shown == 1, "ad shown %d times after four games, expected 1" % ad.shown)
	check(_ads()._games == 0 and _ads()._interstitial == null, "count or ad not cleared after showing it")
	_start(null)


func test_no_ad_ready_waits_for_the_next_game() -> void:
	var main = await load_main()
	_start(null)
	for i in 5:
		_play_and_reset(main)
	check(main.symbolsForRows == [2, 3, 6, 7], "the game did not go on without an ad")
	var ad := FakeAd.new()
	_ads()._interstitial = ad
	_reset_button(main).pressed.emit()
	check(ad.shown == 0, "late ad shown by a reset without a move")
	_play_and_reset(main)
	check(ad.shown == 1, "late ad not shown after the next played game")
	_start(null)


## A won game counts when the player leaves the final scene; leaving the app
## builds a new game too, but shows no ad.
func test_final_scene_counts_and_scene_change_does_not() -> void:
	await load_main()
	var ad := FakeAd.new()
	_start(ad)
	_ads()._games = 3
	_ads()._moved = true
	scene_manager().go_to_finalScene()
	var final = await wait_for_scene("finalScene")
	check(ad.shown == 0, "ad shown between the win and the final scene")
	scene_manager().go_to_main()  # what Exit does on Android
	await tree.process_frame
	await wait_for_scene("main")
	check(ad.shown == 0, "ad shown by a scene change without the reset button")
	scene_manager().go_to_finalScene()
	await tree.process_frame
	final = await wait_for_scene("finalScene")
	_reset_button(final).pressed.emit()
	check(ad.shown == 1, "ad not shown when leaving the final scene")
	_start(null)
	await tree.process_frame
	await wait_for_scene("main")


## Bought in the middle of a session, then refunded (Task 27).
func test_no_ads_after_the_purchase() -> void:
	var main = await load_main()
	var ad := FakeAd.new()
	_start(ad)
	var store := tree.root.get_node("Store")
	store._set_removed(true)
	check(ad.destroyed == 0 and _ads()._interstitial == null, "loaded ad kept, or destroyed, after the purchase")
	ad = FakeAd.new()
	_ads()._interstitial = ad
	for i in 5:
		_play_and_reset(main)
	check(ad.shown == 0, "ad shown to a player who bought the removal")
	store._set_removed(false)
	_start(ad)
	for i in 4:
		_play_and_reset(main)
	check(ad.shown == 1, "no ads after a refund")
	_start(null)


func test_privacy_button() -> void:
	var main = await load_main()
	var button: Button = main.get_node("CanvasLayer").get_child(0) \
			.get_node("settingsPanel/box/items/tabs/Settings/privacyButton")
	check(not button.visible, "privacy button visible although Google does not ask for it")
	_ads().privacy_options_changed.emit(true)
	check(button.visible, "privacy button hidden although Google asks for it")
	check(TranslationServer.get_translation_object("es").get_message("Privacy options") != "", "no Spanish text")
	_ads().privacy_options_changed.emit(false)
	check(not button.visible, "privacy button still visible")
