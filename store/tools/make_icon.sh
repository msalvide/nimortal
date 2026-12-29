#!/bin/sh
# App icon (Task 25, 2026-12-29): the Guardian over dark bronze with a warm glow.
# Run from the repository root in Git Bash:  sh store/tools/make_icon.sh <godot console exe>
# Writes app/icon/*.png (launcher icons) and store/graphics/icon_512.png (Play listing).
set -e
T=$(mktemp -d); W=$(cygpath -m "$T"); ff="ffmpeg -v error -y"
"$1" --path app --audio-driver Dummy --resolution 1000x1000 -s "$(cygpath -m "$PWD/store/tools/render_icon_source.gd")" -- "$W/src.png" >/dev/null 2>&1
BOX=$(ffmpeg -hide_banner -loop 1 -i "$W/src.png" -vf "alphaextract,cropdetect=limit=8:round=2:reset=0" -frames:v 5 -f null - 2>&1 | grep -o 'crop=[0-9:]*' | tail -1)
echo "Guardian: $BOX"
# 864 px = 108 dp. Launchers show the inner 72 dp (576 px); 66 dp (528 px) are always visible.
$ff -f lavfi -i "color=black:s=864x864,format=rgb24,geq=r='28+120*exp(-(pow(X-432,2)+pow(Y-420,2))/52000)':g='14+58*exp(-(pow(X-432,2)+pow(Y-420,2))/52000)':b='8+16*exp(-(pow(X-432,2)+pow(Y-420,2))/52000)'" -frames:v 1 "$W/bg.png"
$ff -f lavfi -i "color=black@0:s=864x864,format=rgba" -i "$W/src.png" -filter_complex "[1]$BOX,scale=-1:480:flags=lanczos[g];[0][g]overlay=(W-w)/2:(H-h)/2:format=auto" -frames:v 1 "$W/figure.png"
# The glow goes into the foreground layer, so that it follows the figure.
$ff -f lavfi -i "color=black@0:s=864x864,format=rgba" -i "$W/figure.png" -filter_complex "[1]split[f][s];[s]gblur=sigma=34,lutrgb=r=255:g=130:b=20,colorchannelmixer=aa=0.5[g];[0][g]overlay=format=auto[b];[b][f]overlay=format=auto" -frames:v 1 "$W/fg.png"
$ff -i "$W/bg.png" -i "$W/fg.png" -filter_complex "[0][1]overlay=format=auto,format=rgb24" -frames:v 1 "$W/full.png"
$ff -i "$W/bg.png" -vf scale=432:432:flags=lanczos app/icon/background.png
$ff -i "$W/fg.png" -vf scale=432:432:flags=lanczos app/icon/foreground.png
# Themed icons use only the alpha: light parts opaque, shaded parts see-through.
$ff -i "$W/figure.png" -vf "format=rgba,geq=r=255:g=255:b=255:a='alpha(X,Y)/255*clip((g(X,Y)-120)*2.6,0,255)',scale=432:432:flags=lanczos" -frames:v 1 app/icon/monochrome.png
$ff -i "$W/full.png" -vf "crop=560:560,scale=192:192:flags=lanczos" app/icon/icon.png
$ff -i "$W/full.png" -vf "crop=560:560,scale=512:512:flags=lanczos,format=rgba" store/graphics/icon_512.png
rm -r "$T"
