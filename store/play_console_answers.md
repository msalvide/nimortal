# Nimortal — Play Console answers (Task 25)

For version 0.9.0, the first closed test: no ads, no purchases, no accounts. Prepared 2026-12-29. **To redo before the version with ads** (rows marked *ads*). The labels in the console may differ a little.

| Form | Answer |
|---|---|
| Privacy policy | `https://msalvide.github.io/nimortal-privacy.html` |
| App access | All functionality is available without special access |
| Ads (*ads*) | No, the app does not contain ads |
| Content rating | Category: Game. Violence, fear, sexuality, language, controlled substances, gambling: No. Users communicate or share content: No. Shares location: No. Digital purchases: No. Web browser: No |
| Target audience | 13–15, 16–17, 18 and over (decision of the user, 2026-12-29) |
| Appeals to children unintentionally | No: abstract strategy game; the listing does not aim at children |
| Data safety (*ads*) | Collects or shares user data: No. Settings stay on the device and are not "collected" |
| Advertising ID (*ads*) | No |
| Government app | No |
| Financial features | None |
| Health | None |
| Category | Game → Puzzle (chosen by the user, 2026-12-30, who did not see Board in the list) |
| Contact details | The same public contact as *Join the Points!* |
| Countries of the closed test | Those of the testers |

## AI label of the pictures (store listing, 2026-12-29)

Answer: "Label resources as created or edited with AI". Origin, told by the user: the temple inscriptions, the door symbol and the sign on the Guardian's helmet were made with ChatGPT or Gemini; the double helix and the wall figures were drawn by the user.

- Mark: `icon_512.png` (helmet sign), `feature_graphic.png`, screenshots 1, 2, 3, 4 and 6, in the three languages.
- Do not mark: screenshot 5 (fountain).
- Google's page names only images and videos. The music of the final scene is labelled AI-generated on Pixabay: look at this again before uploading a video with it.

## Content rating as entered (user, 2026-12-29)

All questions "No". Result shown by the console: everyone / all ages in every region (ESRB Everyone, PEGI 3, USK all ages, ClassInd all ages, IARC 3+). To review if purchases are added (question about digital purchases).

## Version with ads (version code 2, prepared 2026-12-30; Data safety saved that day, the rest still to enter)

Replaces the rows marked *ads* above. Enter it together with the release of code 2, after the new privacy policy is online. Basis: the answers of *Join the Points!* and Google's page on the data of its ads SDK (developers.google.com, "Google Play's data disclosure requirements").

| Form | Answer |
|---|---|
| Ads | Yes, the app contains ads |
| Advertising ID | Yes. Purposes: advertising or marketing, analytics, fraud prevention |
| Data safety: collects or shares data | Yes. Encrypted in transit: yes. Accounts: none |
| Data types (each one: collected and shared, required) | Approximate location; app interactions; crash logs; diagnostics; device or other IDs |
| Purposes | Advertising or marketing; fraud prevention, security and compliance; analytics (all types except location) |
| Details | Not processed ephemerally; no login with outside accounts; way to request data deletion: No |
| Not declared | Settings (language, volumes): they never leave the device |
| Content rating | No change: ads are not a question of digital purchases. If the form asks about ads, answer Yes |

An active build without the `AD_ID` permission blocks new releases once the declaration says "Yes" (playbook §2): put code 2 on the internal test track as well.

Release notes of 0.9.1 (2), closed and internal tests:

```
<en-US>
The game now shows an ad every four games. Thank you for testing Nimortal!
</en-US>
<es-419>
El juego ahora muestra un anuncio cada cuatro partidas. ¡Gracias por probar Nimortal!
</es-419>
<es-ES>
El juego ahora muestra un anuncio cada cuatro partidas. ¡Gracias por probar Nimortal!
</es-ES>
```

## Version with the purchase (0.9.2, version code 3, prepared 2026-12-31, nothing entered yet)

Changes to the answers above; everything else stays. Basis: the answers of *Join the Points!* and the playbook §5–§6. The labels in the console may differ a little.

| Form | Answer |
|---|---|
| Product (Monetize with Play → Products → One-time products, "Unique products" in the translated console) | ID `remove_ads` (permanent), non-consumable, price USD 1.00, active. The payments profile already exists |
| Product name and description (50 characters or more), en-US | "Remove ads" / "Removes all ads from the game. One-time payment, no subscription." |
| Product name and description, es-419 and es-ES | "Quitar anuncios" / "Elimina los anuncios del juego. Pago único, sin suscripción." |
| Promo codes (Monetize → Promo codes) | A promotion "Review access" for `remove_ads`, 5 single-use codes, one year. The user keeps the codes; never in Git |
| License testing (developer home → Manage account → Play app settings → Monetization settings) | The user's own Google account, to buy without paying |
| App access | Yes, part of the app needs a payment. Entry "Ad-free version": one promo code and the steps below |
| Data safety | Add Financial info → Purchase history: collected, not shared, not ephemeral, optional, purpose App functionality. The ads types stay |
| Content rating | Answer the questionnaire again: digital purchases = Yes |
| Privacy policy | New pages with the section "Purchase", online before sending the version |

Steps for the reviewers (App access):

```
The game is fully playable without paying. The only paid item removes the ads.
To try it: open the game, tap the gear button (bottom right), tap "Remove ads", and in Google Play's dialog choose "Redeem code" as the payment method and enter the promo code.
```

Order: 1) privacy pages; 2) bundle 3 uploaded (the console may only allow products once a bundle with the BILLING permission is there); 3) product, codes, forms; 4) send for review.

Release notes of 0.9.2 (3):

```
<en-US>
New: you can remove the ads with a one-time purchase, in Settings.
</en-US>
<es-419>
Novedad: puedes quitar los anuncios con una compra única, en Ajustes.
</es-419>
<es-ES>
Novedad: puedes quitar los anuncios con una compra única, en Ajustes.
</es-ES>
```
