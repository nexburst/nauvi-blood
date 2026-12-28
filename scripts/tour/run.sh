#!/bin/bash
# run.sh OUT [SCENE…]            films the tour: the desktop app on the kind cluster, played by story.py, without a window on screen.
# SCOUT=1 run.sh OUT [SCENE…]    a few pictures per scene instead and one sheet of each, OUT/SCENE.png.
# A scene is a function of story.py; without any, all of them, and then OUT/tour.mp4. It makes the namespace tienda and deletes it
# (KEEP=1 leaves it). Needs .100x/kind.kubeconfig (or KIND_KUBECONFIG), helm, ffmpeg, swiftc, and CHART, the demo-chart of the
# original (scripts/test-cluster/charts/demo-chart).
set -e
cd "$(dirname "$0")/../.."
[ -n "$1" ] || { sed -n 2,6p "$0"; exit 2; }
mkdir -p "$1"; export OUT=$(realpath "$1") SCOUT KUBE=${KIND_KUBECONFIG:-$PWD/.100x/kind.kubeconfig}; shift
k() { kubectl --kubeconfig "$KUBE" "$@"; }
[ -n "$KEEP" ] || trap 'k delete ns tienda --wait=false > /dev/null' EXIT
export HELM_CONFIG_HOME=$OUT/helm HELM_CACHE_HOME=$OUT/helm HELM_DATA_HOME=$OUT/helm
k apply --server-side --force-conflicts -f scripts/tour/shop.yaml > /dev/null  # so that no last-applied note is in the YAML on film
if ! k -n tienda get secret sh.helm.release.v1.catalogo.v2 > /dev/null 2>&1; then
  sed 's/nbd-play/tienda/' scripts/compare/reports.py | python3 - | k apply -f - > /dev/null
  for g in hola bienvenidos; do helm --kubeconfig "$KUBE" upgrade --install catalogo "$CHART" -n tienda --set greeting=$g > /dev/null; done
fi
k -n tienda rollout status deploy/web deploy/api --timeout=90s > /dev/null
# Two more clusters for the catalog. Nothing answers there.
cat > "$OUT/equipo.yaml" <<Y
apiVersion: v1
kind: Config
clusters: [{name: staging, cluster: {server: "https://127.0.0.1:1"}}, {name: desarrollo, cluster: {server: "https://127.0.0.1:2"}}]
users: [{name: nadie, user: {token: x}}]
contexts: [{name: staging, context: {cluster: staging, user: nadie}}, {name: desarrollo, context: {cluster: desarrollo, user: nadie}}]
Y
scene() {
  d=$OUT/$1; rm -rf "$d"; mkdir -p "$d"/{f,cfg,home}
  cat > "$d/cfg/settings.json" <<J
{"version":1,"theme":"dark","welcomed":true,"tips":false,"check_updates":false,"image_security":{"enabled":true},"favourites":["staging"],
"kubeconfig_sources":["$OUT/equipo.yaml"],"contexts":{"staging":{"display_name":"Staging EU","color":"#22c55e","mode":"protected"}}}
J
  python3 scripts/tour/tour.py "$d" "$1" ${SCOUT:+--scout}
  env -i HOME="$d/home" TMPDIR="$TMPDIR" PATH=/usr/bin:/bin:/opt/homebrew/bin SHELL=/bin/sh HELM_CONFIG_HOME="$HELM_CONFIG_HOME" \
    HELM_CACHE_HOME="$HELM_CACHE_HOME" HELM_DATA_HOME="$HELM_DATA_HOME" \
    target/nauvi-desktop --kubeconfig "$KUBE" --config-dir "$d/cfg" --play "$d/steps" > "$d/log" 2>&1 || { echo "$1 stopped: $(tail -1 "$d/log")"; return 1; }
  [ -z "$SCOUT" ] || ffmpeg -v error -y -pattern_type glob -i "$d/f/*.png" -vf scale=1280:-1,tile=3x4 -frames:v 1 -update 1 "$OUT/$1.png"
}
cut() {  # one scene as film; it fades in from the last picture of the one before
  "$OUT/film" "$@" | ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i - -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$OUT/$(basename "$1").mp4"
}
export -f scene cut
all=$(sed -n 's/^def \(s[0-9]*_[a-z]*\).*/\1/p' scripts/tour/story.py)
# Two apps at a time, with more the GPU runs out of memory; once more if it does. The scene that scales goes last: others show its pods.
printf '%s\n' ${@:-$all} | sort -t_ -k2,2.7 | grep -v escalar | xargs -P 2 -I{} bash -c 'scene {} || scene {}'
[[ " ${*:-$all} " != *escalar* ]] || scene s06_escalar || scene s06_escalar
[ -z "$SCOUT" ] || exit 0
swiftc -O scripts/tour/film.swift -o "$OUT/film"
was=title; for s in $all end; do echo "$OUT/$s $OUT/$was"; was=$s; done | (echo "$OUT/title"; cat) | xargs -P 4 -L 1 bash -c 'cut "$@"' _
for s in title $all end; do echo "file '$OUT/$s.mp4'"; done > "$OUT/list"
swiftc -O scripts/tour/sound.swift -o "$OUT/sound"
"$OUT/sound" "$OUT/sound.wav" 3 $(printf "$OUT/%s " $all)
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/list" -i "$OUT/sound.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT/tour.mp4"
