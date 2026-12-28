#!/bin/bash
# Pictures of 18 views, the original on the left and ours on the right, at 1280x800 in both themes: docs/compare/*.jpg.
#
#   scripts/compare/run.sh NAUVI_SOURCE REF_UI [VIEW-REGEX]      REF_UI: see scripts/ref.mjs
#
# The original's window is its own Svelte code on its fake backend, ours is target/nauvi-desktop on the kind cluster of
# .100x/kind.kubeconfig, so the objects shown are not the same ones. It makes the namespaces nbd-play and nbh-packs and deletes them.
set -e
cd "$(dirname "$0")/../.."
src=$1 pick=${3:-.}; export REF_UI=$2
kube=${KIND_KUBECONFIG:-$PWD/.100x/kind.kubeconfig} work=$(mktemp -d) out=$PWD/docs/compare
k() { kubectl --kubeconfig "$kube" "$@"; }
export HELM_CONFIG_HOME=$work/helm HELM_CACHE_HOME=$work/helm HELM_DATA_HOME=$work/helm
h() { helm --kubeconfig "$kube" "$@" > /dev/null; }
trap 'k delete ns nbd-play nbh-packs --wait=false > /dev/null; rm -rf "$work"' EXIT
k wait --for=delete ns/nbd-play ns/nbh-packs --timeout=60s > /dev/null 2>&1 || true
mkdir -p "$out" "$work/helm"
k apply -f play/dock.yaml -f play/fwd.yaml > /dev/null
python3 scripts/compare/reports.py | k apply -f - > /dev/null
h upgrade --install web "$src/scripts/test-cluster/charts/demo-chart" -n nbh-packs --create-namespace
h upgrade --install web "$src/scripts/test-cluster/charts/demo-chart" -n nbh-packs --set greeting=bye
k -n nbd-play wait pod --all --for=condition=Ready --timeout=90s > /dev/null
cat > "$work/more.yaml" <<Y
apiVersion: v1
kind: Config
clusters: [{name: dead, cluster: {server: "https://127.0.0.1:1"}}, {name: staging, cluster: {server: "https://127.0.0.1:2"}}]
users: [{name: dead, user: {token: x}}]
contexts: [{name: dead, context: {cluster: dead, user: dead}}, {name: staging, context: {cluster: staging, user: dead}}]
Y
ours() {
  d=$work/$1; mkdir -p "$d/home" "$d/cfg"
  cat > "$d/cfg/settings.json" <<J
{"version":1,"theme":"$1","welcomed":true,"tips":false,"check_updates":false,"kubeconfig_sources":["$work/more.yaml"],"favourites":["staging"],"image_security":{"enabled":true},
"contexts":{"staging":{"display_name":"Staging EU","color":"#22c55e","mode":"protected"}}}
J
  sed "s#SHOT#$d#; s#19080#$2#" scripts/compare/ours.txt > "$d/steps"   # both run at once, so each needs a port of its own
  HOME=$d/home target/nauvi-desktop --kubeconfig "$kube" --config-dir "$d/cfg" --play "$d/steps" 2>&1 | grep -v "INFO nauvi" || true
}
ours dark 19080 & ours light 19081 & wait
[ -n "$(ls "$work"/dark/18*.png "$work"/light/18*.png 2>/dev/null | sed -n 2p)" ] || { echo "ours stopped early"; [ -z "$KEEP" ] || cp -R "$work" "$KEEP"; exit 1; }
ref() { VIEW=$1 node scripts/ref.mjs "$work/$1-$2.png" $([ "$2" = light ] && echo --light) --steps scripts/compare/ref.mjs || echo "no original for $1 $2"; }
pair() {
  ref "$1" "$2"
  ffmpeg -v error -y -i "$work/$1-$2.png" -i "$work/$2/$1.png" -filter_complex "[0]scale=1280:800:flags=lanczos,pad=1290:800[a];[1]scale=1280:800:flags=lanczos[b];[a][b]hstack" -q:v 4 "$out/$1-$2.jpg"
}
export -f ref pair; export work out
views=$(sed -n 's#^shot SHOT/\(.*\)\.png#\1#p' scripts/compare/ours.txt | grep -E "$pick")
for t in dark light; do for v in $views; do echo "$v $t"; done; done | xargs -P 4 -L 1 bash -c 'pair "$1" "$2"' _
ls "$out" | wc -l
