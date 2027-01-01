extends "res://tests/game_test.gd"
## Purchase that removes the ads (Task 27, 2026-12-31), against a fake Google
## Play. The real store only answers a version installed from Google Play.

const StoreScript := preload("res://scripts/store.gd")


## Answers a frame later, as the real one does.
class FakeBilling extends BillingClient:
	var online := true
	var up := false
	var owned: Array = []
	var acknowledged: Array = []
	## What the purchase dialog reports.
	var dialog := {}
	## Google Play answers without the product.
	var no_details := false

	func start_connection() -> void:
		up = online
		if online:
			connected.emit.call_deferred()
		else:
			connect_error.emit.call_deferred(2, "offline")

	func is_ready() -> bool:
		return up

	func query_purchases(_type: ProductType, _suspended := false) -> void:
		query_purchases_response.emit.call_deferred({"response_code": 0, "purchases": owned})

	func query_product_details(_list: PackedStringArray, _type: ProductType) -> void:
		if no_details:
			query_product_details_response.emit.call_deferred({"response_code": 6, "product_details": []})
			return
		query_product_details_response.emit.call_deferred({"response_code": 0, "product_details": [
			{"product_id": "remove_ads", "one_time_purchase_offer_details_list": [{"formatted_price": "US$1.00"}]}]})

	func purchase(_id: String, _option := "", _offer := "", _personalized := false) -> Dictionary:
		on_purchase_updated.emit.call_deferred(dialog)
		return {"response_code": 0}

	func acknowledge_purchase(token: String) -> void:
		acknowledged.append(token)


func _settings() -> Node:
	return tree.root.get_node("Settings")


func _item(state: int, acknowledged := false, id := "remove_ads") -> Dictionary:
	return {"product_ids": [id], "purchase_state": state, "is_acknowledged": acknowledged, "purchase_token": "token"}


func _store(billing: FakeBilling) -> Node:
	var store: Node = StoreScript.new()
	store._use(billing)
	return store


func test_purchases_read_at_start() -> void:
	_settings().set_ads_removed(false)
	var billing := FakeBilling.new()
	var store := _store(billing)
	check(await store.check_purchases() == store.Check.NOT_OWNED, "nothing bought, but reported as owned")
	billing.owned = [_item(BillingClient.PurchaseState.PURCHASED, true, "other")]
	check(await store.check_purchases() == store.Check.NOT_OWNED, "another product removes the ads")
	billing.owned = [_item(BillingClient.PurchaseState.PENDING)]
	check(await store.check_purchases() == store.Check.NOT_OWNED, "a pending payment removes the ads")
	check(billing.acknowledged.is_empty(), "acknowledged something not bought")
	billing.owned = [_item(BillingClient.PurchaseState.PURCHASED)]
	check(await store.check_purchases() == store.Check.OWNED, "purchase not found")
	check(billing.acknowledged == ["token"], "purchase not acknowledged: Google would refund it")
	check(store.price() == "US$1.00", "price '%s'" % store.price())
	_settings().ads_removed = false
	_settings().load_settings()
	check(_settings().ads_removed, "purchase not saved")
	billing.owned = []
	await store.check_purchases()
	check(not _settings().ads_removed, "refunded purchase still removes the ads")
	store.queue_free()


func test_offline_keeps_the_purchase() -> void:
	var billing := FakeBilling.new()
	billing.online = false
	var store := _store(billing)
	_settings().set_ads_removed(true)
	check(await store.check_purchases() == store.Check.ERROR, "offline check gave an answer")
	check(await store.purchase() == store.Purchase.ERROR, "offline purchase did not fail")
	check(_settings().ads_removed, "purchase lost while offline")
	_settings().set_ads_removed(false)
	store.queue_free()


func test_purchase_results() -> void:
	_settings().set_ads_removed(false)
	var billing := FakeBilling.new()
	var store := _store(billing)
	billing.dialog = {"response_code": BillingClient.BillingResponseCode.USER_CANCELED}
	check(await store.purchase() == store.Purchase.CANCELED, "cancel not reported")
	billing.dialog = {"response_code": 0, "purchases": [_item(BillingClient.PurchaseState.PENDING)]}
	check(await store.purchase() == store.Purchase.PENDING, "pending payment not reported")
	billing.dialog = {"response_code": BillingClient.BillingResponseCode.ERROR}
	check(await store.purchase() == store.Purchase.ERROR, "error not reported")
	check(not _settings().ads_removed, "ads removed without a payment")
	billing.dialog = {"response_code": 0, "purchases": [_item(BillingClient.PurchaseState.PURCHASED)]}
	check(await store.purchase() == store.Purchase.DONE, "purchase not reported")
	check(_settings().ads_removed and billing.acknowledged == ["token"], "purchase not saved or not acknowledged")
	_settings().set_ads_removed(false)
	billing.owned = [_item(BillingClient.PurchaseState.PURCHASED, true)]
	billing.dialog = {"response_code": BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED}
	check(await store.purchase() == store.Purchase.DONE, "already owned: not restored")
	check(_settings().ads_removed, "already owned: ads still on")
	_settings().set_ads_removed(false)
	store.queue_free()


func test_settings_buttons() -> void:
	_settings().set_ads_removed(false)
	_settings().set_language("en")
	var main = await load_main()
	var ui: Control = main.get_node("CanvasLayer").get_child(0)
	ui._on_setting_button_pressed()
	var tab: Node = ui.get_node("settingsPanel/box/items/tabs/Settings")
	var buy: Button = tab.get_node("purchase/removeAds")
	var restore: Button = tab.get_node("purchase/restore")
	var message: Label = tab.get_node("purchaseMessage")
	check(buy.is_visible_in_tree() and restore.is_visible_in_tree(), "purchase buttons not shown")
	check(buy.text == "Remove ads (US$ 1.00)", "button text '%s'" % buy.text)
	restore.pressed.emit()
	await tree.process_frame
	check(message.visible and message.text.begins_with("No purchase"), "restore without a purchase: '%s'" % message.text)
	_settings().set_language("es")
	await tree.process_frame
	check(buy.text == "Quitar anuncios (US$ 1.00)", "Spanish button text '%s'" % buy.text)
	var es := TranslationServer.get_translation_object("es")
	for text in ["Restore purchase", "The ads are removed. Thank you!", "No purchase found for this Google account.",
			"Payment pending. The ads will go when Google Play confirms it.", "Google Play is not available. Try again later."]:
		check(es.get_message(text) != "", "no Spanish text for '%s'" % text)
	# Everything at once, also Google's privacy button: it must fit the window.
	tab.get_node("privacyButton").visible = true
	message.text = "Payment pending. The ads will go when Google Play confirms it."
	message.visible = true
	await tree.process_frame
	await tree.process_frame
	var box: Control = ui.get_node("settingsPanel/box")
	check(box.size.y <= 620.0 and box.size.x <= 1020.0, "settings window grew to %s" % box.size)
	buy.pressed.emit()
	await tree.process_frame
	check(_settings().ads_removed, "Remove ads did not buy")
	check(not buy.visible and message.visible, "no thank-you after the purchase")
	restore.pressed.emit()
	check(not _settings().ads_removed and buy.visible, "test build cannot go back to the ads")
	_settings().set_language("en")


## Google Play answers after the buttons are made (bug found on the A11 with
## 0.9.2 (3): the price never appeared).
func test_late_price_reaches_the_button() -> void:
	_settings().set_ads_removed(false)
	_settings().set_language("en")
	var store: Node = tree.root.get_node("Store")
	var billing := FakeBilling.new()
	store._use(billing)
	var main = await load_main()
	var buy: Button = main.get_node("CanvasLayer").get_child(0).get_node(
			"settingsPanel/box/items/tabs/Settings/purchase/removeAds")
	check(buy.text == "Remove ads", "price shown before it is known: '%s'" % buy.text)
	await store.check_purchases()
	await tree.process_frame
	check(buy.text == "Remove ads (US$1.00)", "late price not shown: '%s'" % buy.text)
	store._billing = null
	store._details_loaded = false
	store._price = ""
	billing.queue_free()


## The answer at the start had no product: opening Settings asks again (bug
## found on the A11, 2027-01-01).
func test_price_asked_again_in_settings() -> void:
	_settings().set_ads_removed(false)
	_settings().set_language("en")
	var store: Node = tree.root.get_node("Store")
	var billing := FakeBilling.new()
	billing.no_details = true
	store._use(billing)
	var main = await load_main()
	var ui: Node = main.get_node("CanvasLayer").get_child(0)
	var buy: Button = ui.get_node("settingsPanel/box/items/tabs/Settings/purchase/removeAds")
	await store.check_purchases()
	await tree.process_frame
	check(buy.text == "Remove ads", "price without an answer: '%s'" % buy.text)
	billing.no_details = false
	ui._on_setting_button_pressed()
	await tree.process_frame
	await tree.process_frame
	check(buy.text == "Remove ads (US$1.00)", "price not asked again: '%s'" % buy.text)
	store._billing = null
	store._details_loaded = false
	store._price = ""
	billing.queue_free()


## Google Play already connected when the game starts, so no `connected` signal
## (cause of the missing price on the A11, 2027-01-01).
func test_price_when_already_connected() -> void:
	var billing := FakeBilling.new()
	billing.up = true
	var store := _store(billing)
	await store.check_purchases()
	await tree.process_frame
	check(store.price() == "US$1.00", "no price at the start: '%s'" % store.price())
	store.queue_free()
