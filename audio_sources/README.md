# Audio sources (Task 21)

Original files as provided by the user, kept outside `app/` so they do not go into the APK.
The game uses the copies in `app/audio/` (sounds trimmed, mono, peak -3 dB; music unchanged, except `finalSceneMusic.ogg`, see below).
Links given by the user on 2026-12-27 (`backgroundMusic2.ogg`: 2026-12-29).

| File | Title | Author | Licence | Link |
|---|---|---|---|---|
| `backgroundMusic.ogg` (replaced 2026-12-29, not in the game) | Cave Theme | Brandon75689 (submitted by HaelDB) | CC0 (also offered under OGA-BY 3.0); we use CC0 | https://opengameart.org/content/cave-theme |
| `backgroundMusic2.ogg` (in the game as `backgroundMusic.ogg`) | Ancient Odyssey _ Mystic Middle Eastern & Ethnic Cinematic Music | ONECinematicStudio | Pixabay Content License | https://pixabay.com/music/orchestral-ancient-odyssey-mystic-middle-eastern-amp-ethnic-cinematic-music-529047/ |
| `finalSceneMusic.ogg` | Infinite Energy Within (labelled AI-generated) | djovan | Pixabay Content License | https://pixabay.com/sv/music/omgivande-infinite-energy-within-497084/ |
| `selectVase.wav` | Minimal Pop Click UI 2 | floraphonic | Pixabay Content License | https://pixabay.com/sound-effects/film-special-effects-minimal-pop-click-ui-2-198302/ |
| `deleteVase.wav` | Fire Sound Effects | Alice_soundz | Pixabay Content License | https://pixabay.com/sound-effects/film-special-effects-fire-sound-effects-224089/ |
| `buttonsUI.wav` | Select Button UI | Emilianodleon | Pixabay Content License | https://pixabay.com/sound-effects/film-special-effects-select-button-ui-395763/ |
| `reset.wav` | Short Fire Whoosh_1 | DJARTMUSIC | Pixabay Content License | https://pixabay.com/sound-effects/film-special-effects-short-fire-whoosh-1-317280/ |
| `gong.wav` (in the game as `victory.wav`, 3 s) | gong | BOSS MUSIC (Freesound), via freesound_community | Pixabay Content License | https://pixabay.com/es/sound-effects/pel%C3%ADculas-y-efectos-especiales-gong-91013/ |
| `playerLose.wav` | Evil laughter | BrainClaim (Freesound), via freesound_community | Pixabay Content License | https://pixabay.com/sound-effects/horror-evil-laughter-104035/ |
| `playerWin.wav` | SFX - Growl | TheStoryRug | Pixabay Content License | https://pixabay.com/fr/sound-effects/horreur-sfx-growl-206276/ |
| `templeDoors2.wav` (in the game as `templeDoors.wav`, seconds 7.6 to 10.0) | Tectonic Passage | KRNBEATZ | Pixabay Content License | https://pixabay.com/sound-effects/film-special-effects-tectonic-passage-418836/ |
| `templeDoors.wav` (replaced, not in the game) | Stone Door | bonebrah | CC0 | https://opengameart.org/content/stone-door |

Pixabay terms: https://pixabay.com/service/terms/ (version of 2026-10-20, read 2026-12-27).
Commercial use allowed, no credit required, no standalone redistribution.

OpenGameArt pages: text copied by the user on 2026-12-27 in `openGameArt.txt`. CC0 needs no credit;
for "Cave Theme" the uploader HaelDB suggests "Haeldb" or "Brandon Morris" if one is given (comment of 2013).
The user wrote to the author on 2026-12-27 about using it in the app; answer pending.

## `finalSceneMusic.ogg` in the game (2026-12-29)

Less bass, more mids and treble, so that it carries on a phone speaker. Made from the original in this folder,
from the repository root (always start from the original, not from the copy in `app/audio/`):

    ffmpeg -y -i audio_sources/finalSceneMusic.ogg -map 0:a:0 -map_metadata -1 -af "bass=g=-6:f=200,treble=g=4:f=800,volume=3dB,alimiter=limit=0.89:level=false" -ar 48000 -c:a libvorbis -q:a 4 app/audio/finalSceneMusic.ogg
