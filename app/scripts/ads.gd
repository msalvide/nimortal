extends Node
## Ads (Task 26, 2026-12-30), through the Poing Studios AdMob plugin
## (addons/admob, v5.1.0). Autoload "Ads": the count goes on when the scene
## changes. Same order as in Join the Points!: Google's consent message (UMP)
## where the law asks for it, then the Mobile Ads SDK, then the first ad.
##
## User decisions (2026-12-29 and 2026-12-30): one full-screen ad every GAMES_PER_AD
## games, as the new game starts; only games with at least one move count, so
## resetting to look for a good random board shows no ad. It listens to the
## reset button of both scenes, never to the scene change: Exit also builds a
## new game, behind the closed app. No ad ready (offline, no fill): the game
## goes on, and the ad comes after the next played game.
##
## Nothing for players who bought the removal (Store, Task 27): no consent
## message, no SDK, no ad. If the purchase is refunded, the ads come back.
##
## Android only: elsewhere (desktop, editor, tests) nothing is requested.

## True when Google's privacy options (button in Settings) must be offered.
signal privacy_options_changed(required: bool)

const GAMES_PER_AD := 4
## Google's test ad unit, always used by debug builds (never tap live ads of
## your own app). Release builds use LIVE_INTERSTITIAL_ID ("Interstitial new
## game"). The AdMob app ID is in project.godot (admob/general/android/app_id).
const TEST_INTERSTITIAL_ID := "ca-app-pub-3940256099942544/1033173712"
const LIVE_INTERSTITIAL_ID := "ca-app-pub-2041856645066774/5964890386"
## Debug builds on these devices behave as if they were in the EEA, to see the
## consent message; release builds and other devices are not affected. UMP
## prints the hashed ID in logcat ("addTestDeviceHashedId").
const DEBUG_EEA_DEVICES: Array[String] = ["1E7AFDA9A4A6EF58E1FC72DA66FDA8F8"]  # Galaxy A11

## The player has put out a vessel in the current game.
var _moved := false
## Games with a move finished or abandoned since the last ad.
var _games := 0
var _interstitial: InterstitialAd
var _loading := false
## The SDK is initialized; loading before that crashes the app.
var _sdk_ready := false
var _consent_asked := false


func _ready() -> void:
	EventBus.SymbolsPlayerDelete.connect(func(_button) -> void: _moved = true)
	EventBus.Reset.connect(_on_reset)
	Store.ads_removed_changed.connect(_on_ads_removed_changed)
	if is_supported() and not Settings.ads_removed:
		_ask_consent.call_deferred()


static func is_supported() -> bool:
	return OS.get_name() == "Android" and Engine.has_singleton("PoingGodotAdMob")


## True when Google requires a way to change the consent.
func privacy_options_required() -> bool:
	return _consent_asked and UserMessagingPlatform.consent_information \
			.get_privacy_options_requirement_status() \
			== ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED


## Settings button: Google's form to change the consent.
func show_privacy_options() -> void:
	if privacy_options_required():
		UserMessagingPlatform.show_privacy_options_form(
				func(_error: FormError) -> void: _announce_privacy_options())


func _announce_privacy_options() -> void:
	privacy_options_changed.emit(privacy_options_required())


## Bought: the loaded ad is dropped. Refunded: the ads start, if they had not.
## The ad is not destroyed: this runs while the game comes back from the purchase
## window of Google, where the screen stayed black (Task 27, 2027-01-01).
func _on_ads_removed_changed(removed: bool) -> void:
	if removed:
		_interstitial = null
	elif is_supported() and not _consent_asked:
		_ask_consent()
	else:
		_load_interstitial()


func _on_reset() -> void:
	if Settings.ads_removed:
		return
	if _moved:
		_moved = false
		_games += 1
		if _games >= GAMES_PER_AD and _interstitial != null:
			_games = 0
			_show_interstitial()
			return
	_load_interstitial()


func _show_interstitial() -> void:
	var ad := _interstitial
	_interstitial = null
	var done := func() -> void:
		ad.destroy()
		_load_interstitial()
	var callback := FullScreenContentCallback.new()
	callback.on_ad_dismissed_full_screen_content = done
	callback.on_ad_failed_to_show_full_screen_content = func(_error: AdError) -> void: done.call()
	ad.full_screen_content_callback = callback
	ad.show()


func _load_interstitial() -> void:
	if not _sdk_ready or _loading or _interstitial != null or Settings.ads_removed:
		return
	_loading = true
	var callback := InterstitialAdLoadCallback.new()
	callback.on_ad_loaded = func(ad: InterstitialAd) -> void:
		_loading = false
		if not Settings.ads_removed:  # bought while it was loading: not kept
			_interstitial = ad
	callback.on_ad_failed_to_load = func(_error: LoadAdError) -> void: _loading = false
	InterstitialAdLoader.new().load(
			TEST_INTERSTITIAL_ID if OS.is_debug_build() else LIVE_INTERSTITIAL_ID, AdRequest.new(), callback)


func _ask_consent() -> void:
	_consent_asked = true
	var params := ConsentRequestParameters.new()
	if OS.is_debug_build():
		params.consent_debug_settings = ConsentDebugSettings.new()
		params.consent_debug_settings.debug_geography = DebugGeography.Values.EEA
		params.consent_debug_settings.test_device_hashed_ids = DEBUG_EEA_DEVICES
	# Failure (e.g. offline): the SDK still starts; Google then serves only
	# what the stored consent, or its absence, allows.
	UserMessagingPlatform.consent_information.update(params,
			_on_consent_updated, func(_error: FormError) -> void: _initialize())


func _on_consent_updated() -> void:
	_announce_privacy_options()
	var consent := UserMessagingPlatform.consent_information
	if consent.get_consent_status() == ConsentInformation.ConsentStatus.REQUIRED \
			and consent.get_is_consent_form_available():
		UserMessagingPlatform.load_consent_form(
				func(form: ConsentForm) -> void: form.show(_on_consent_form_closed),
				_on_consent_form_closed)
	else:
		_initialize()


func _on_consent_form_closed(_error: FormError) -> void:
	_announce_privacy_options()
	_initialize()


func _initialize() -> void:
	var listener := OnInitializationCompleteListener.new()
	listener.on_initialization_complete = func(_status: InitializationStatus) -> void:
		_sdk_ready = true
		_load_interstitial()
	MobileAds.initialize(listener)
