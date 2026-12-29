#!/bin/sh
# Feature graphic of the Play listing, 1024 x 500 (Task 25, 2026-12-29).
# From the repository root in Git Bash, after render_store_images.gd:
#   sh store/tools/make_feature_graphic.sh <godot console exe>
set -e
T=$(mktemp -d); W=$(cygpath -m "$T"); ff="ffmpeg -v error -y"
"$1" --path app --audio-driver Dummy --resolution 1000x1000 -s "$(cygpath -m "$PWD/store/tools/render_icon_source.gd")" -- "$W/guardian.png" >/dev/null 2>&1
cp "$(ls app/fonts/GrenzeGotisch*.ttf app/fonts/*/GrenzeGotisch*.ttf 2>/dev/null | head -1)" "$T/title.ttf"
cd "$T"
$ff -i "$OLDPWD/store/graphics/feature_source.png" -i guardian.png -filter_complex "[0]scale=1160:-1,crop=1024:500:68:150,gblur=sigma=1.2,eq=brightness=-0.16:saturation=1.1[b];[1]crop=720:740:280:115,scale=-1:470:flags=lanczos,split[g][s];[s]gblur=sigma=26,lutrgb=r=255:g=130:b=20,colorchannelmixer=aa=0.7[glow];[b][glow]overlay=560:22:format=auto[c];[c][g]overlay=560:22:format=auto,drawtext=fontfile=title.ttf:text=Nimortal:fontsize=150:fontcolor=0xFFD890:x=50:y=165:shadowcolor=black@0.8:shadowx=4:shadowy=4,format=rgb24" -frames:v 1 feature.png
cp feature.png "$OLDPWD/store/graphics/feature_graphic.png"
cd "$OLDPWD"; rm -r "$T"
