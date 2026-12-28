#!/bin/bash
# shots.sh KUBECONFIG OUT   the app at four window sizes in both themes, without a window on screen: three views each, and
# OUT/contact-sheet.png with all of them. Needs ffmpeg for the sheet.
[ $# = 2 ] || { sed -n 2,3p "$0"; exit 2; }
kc=$(realpath "$1") out=$2; cd "$(dirname "$0")/.." && mkdir -p "$out" && out=$(realpath "$out") || exit 1
for z in 760x480 1024x700 1440x900 1920x1080; do for th in dark light; do
    n=$th-$z d=$(mktemp -d)
    mkdir "$d/cfg"; printf '{"version":1,"theme":"%s","welcomed":true,"check_updates":false}' $th > "$d/cfg/settings.json"
    printf 'size %s\nquiet\nwait 800\nquiet\nshot %s-1-overview.png\nkey 2\nquiet\nshot %s-2-pods.png\nkey enter\nkey down\nkey enter\nquiet\nwait 500\nquiet\nshot %s-3-pod.png\n' "${z/x/ }" "$out/$n" "$out/$n" "$out/$n" > "$d/steps"
    env -i HOME="$d" TMPDIR="$TMPDIR" PATH=/usr/bin:/bin target/nauvi-desktop --kubeconfig "$kc" --config-dir "$d/cfg" --play "$d/steps" > "$out/$n.log" 2>&1 || echo "$n failed, see $out/$n.log" &
done; [ $z = 1024x700 ] && wait; done; wait  # four at a time: with more the GPU runs out of memory now and then
# One picture at a time: a filter starts over when the size of what comes in changes.
t=$(mktemp -d); i=0
for f in "$out"/*-[123]-*.png; do ffmpeg -v error -y -i "$f" -vf 'scale=640:400:force_original_aspect_ratio=decrease,pad=644:404:(ow-iw)/2:(oh-ih)/2:gray' "$t/$(printf %03d $i).png"; i=$((i + 1)); done
ffmpeg -v error -y -i "$t/%03d.png" -vf tile=3x8 -frames:v 1 -update 1 "$out/contact-sheet.png"
echo "$i pictures in $out"
