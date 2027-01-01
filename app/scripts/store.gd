extends Node
## One-time purchase that removes the ads (Task 27, user decisions 2026-12-31),
## through the official Google Play Billing plugin (addons/GodotGooglePlayBilling,
## v3.3.0). Autoload "Store". Adapted from store.gd of Join the Points!.
##
## - At start the player's purchases are read from Google Play; the answer
##   (owned or not) replaces the saved flag (Settings.ads_removed). No answer
##   (offline, store error): the flag stays, so an owner sees no ads offline.
## - A completed purchase is acknowledged (Google refunds purchases that are not
##   within 3 days); one left unacknowledged, at the next check.
## - A pending payment (e.g. cash at a shop) counts when Google Play reports it
##   completed.
##
## The store is used by release builds on Android only. Debug builds (phone,
## editor, tests) buy without paying, to try both states.

signal ads_removed_changed(removed: bool)
## Google Play sent the price, some time after the start.
signal price_loaded
signal _connection_result(ok: bool)
signal _purchase_result(result: Purchase)

## Permanent in Play Console.
const PRODUCT_ID := "remove_ads"

enum Check { OWNED, NOT_OWNED, ERROR }
enum Purchase { DONE, CANCELED, PENDING, ERROR }

var _billing: BillingClient
var _connecting := false
## Product details read: needed before a purchase.
var _details_loaded := false
var _price := ""


func _ready() -> void:
	if not is_supported():
		return
	_use(BillingClient.new())
	check_purchases()


func _use(billing: BillingClient) -> void:
	_billing = billing
	add_child(_billing)
	_billing.connected.connect(_on_connected)
	_billing.connect_error.connect(func(_code: int, _message: String) -> void: _on_connection_failed())
	_billing.disconnected.connect(_on_connection_failed)
	_billing.on_purchase_updated.connect(_on_purchase_updated)


static func is_supported() -> bool:
	return OS.get_name() == "Android" and not OS.is_debug_build()


## Price as Google Play writes it for the player ("US$1.00"), "" until known.
func price() -> String:
	return "US$ 1.00" if _billing == null and OS.is_debug_build() else _price


## Asks for the price again when the answer at the start brought none; `price_loaded` tells when it comes.
func request_price() -> void:
	if _billing != null and _billing.is_ready():
		_load_details()


## Reads the purchases from Google Play (at start, and to restore them), and the
## price. Not in `_on_connected`: Google Play is often connected before the game
## asks, and then that signal never comes (A11, 2027-01-01).
func check_purchases() -> Check:
	if _billing == null:
		if OS.is_debug_build():
			return Check.OWNED if Settings.ads_removed else Check.NOT_OWNED
		return Check.ERROR
	if not await _connect():
		return Check.ERROR
	_load_details()
	_billing.query_purchases(BillingClient.ProductType.INAPP)
	var response: Dictionary = await _billing.query_purchases_response
	if response.get("response_code", -1) != BillingClient.BillingResponseCode.OK:
		return Check.ERROR
	var owned := _read_purchases(response.get("purchases", []))
	_set_removed(owned)
	return Check.OWNED if owned else Check.NOT_OWNED


## Google Play's purchase dialog.
func purchase() -> Purchase:
	if _billing == null:
		if OS.is_debug_build():
			_set_removed(true)
			return Purchase.DONE
		return Purchase.ERROR
	if not await _connect() or not await _load_details():
		return Purchase.ERROR
	var launch: Dictionary = _billing.purchase(PRODUCT_ID)
	if launch.get("response_code", -1) != BillingClient.BillingResponseCode.OK:
		return Purchase.ERROR
	return await _purchase_result


## Debug builds only: back to the version with ads.
func undo_test_purchase() -> void:
	if OS.is_debug_build():
		_set_removed(false)


func _set_removed(removed: bool) -> void:
	if removed != Settings.ads_removed:
		Settings.set_ads_removed(removed)
		ads_removed_changed.emit(removed)


func _connect() -> bool:
	if _billing.is_ready():
		return true
	if not _connecting:
		_connecting = true
		_billing.start_connection()
	return await _connection_result


func _on_connected() -> void:
	_connecting = false
	_connection_result.emit(true)


func _on_connection_failed() -> void:
	if _connecting:
		_connecting = false
		_connection_result.emit(false)


func _load_details() -> bool:
	if _details_loaded:
		return true
	_billing.query_product_details(PackedStringArray([PRODUCT_ID]), BillingClient.ProductType.INAPP)
	var response: Dictionary = await _billing.query_product_details_response
	for details: Dictionary in response.get("product_details", []):
		if details.get("product_id") == PRODUCT_ID:
			_details_loaded = true
			var offers = details.get("one_time_purchase_offer_details_list")
			if offers is Array and not offers.is_empty():
				_price = str(offers[0].get("formatted_price", ""))
				price_loaded.emit()
	return _details_loaded


## Purchase dialog closed, or a pending payment completed later.
func _on_purchase_updated(response: Dictionary) -> void:
	match int(response.get("response_code", -1)):
		BillingClient.BillingResponseCode.OK:
			var purchases: Array = response.get("purchases", [])
			if _read_purchases(purchases):
				_set_removed(true)
				_purchase_result.emit(Purchase.DONE)
			else:
				_purchase_result.emit(Purchase.PENDING if _has_pending(purchases) else Purchase.ERROR)
		BillingClient.BillingResponseCode.USER_CANCELED:
			_purchase_result.emit(Purchase.CANCELED)
		BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED:
			var owned := await check_purchases() == Check.OWNED
			_purchase_result.emit(Purchase.DONE if owned else Purchase.ERROR)
		_:
			_purchase_result.emit(Purchase.ERROR)


## True when the product is among `purchases` and paid; acknowledges it when needed.
func _read_purchases(purchases: Array) -> bool:
	var owned := false
	for item: Dictionary in purchases:
		if _is_product(item, BillingClient.PurchaseState.PURCHASED):
			owned = true
			if not item.get("is_acknowledged", false):
				_billing.acknowledge_purchase(item.get("purchase_token", ""))
	return owned


func _has_pending(purchases: Array) -> bool:
	return purchases.any(_is_product.bind(BillingClient.PurchaseState.PENDING))


func _is_product(item: Dictionary, state: BillingClient.PurchaseState) -> bool:
	return PRODUCT_ID in item.get("product_ids", []) and item.get("purchase_state") == state
