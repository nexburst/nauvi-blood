#!/bin/bash
# states.sh KUBECONFIG OUT   the app when there is nothing to show or something is wrong: a user who may only see one empty
# namespace, a cluster out of reach, a refused login, empty lists, filters without hits. OUT/contact-sheet.png has all of
# them, dark, light and small. For a test cluster: makes the namespace `nauvi-states` and deletes it at the end. Needs
# kubectl, and ffmpeg for the sheet.
[ $# = 2 ] || { sed -n 2,5p "$0"; exit 2; }
kc=$(realpath "$1") out=$2; cd "$(dirname "$0")/.." && mkdir -p "$out" && out=$(realpath "$out") || exit 1
k() { kubectl --kubeconfig "$kc" "$@"; }
t=$(mktemp -d); trap 'k delete ns nauvi-states --wait=false > /dev/null' EXIT
k create ns nauvi-states > /dev/null && k -n nauvi-states create sa one > /dev/null || exit 1
k -n nauvi-states create rolebinding one --clusterrole=edit --serviceaccount=nauvi-states:one > /dev/null || exit 1
get() { k config view --raw --minify -o "jsonpath={.clusters[0].cluster.$1}"; }
umask 077
cat > "$t/kc" <<Y
{apiVersion: v1, kind: Config, current-context: limited,
clusters: [{name: k, cluster: {server: "$(get server)", certificate-authority-data: "$(get certificate-authority-data)"}}, {name: gone, cluster: {server: "https://127.0.0.1:1"}}],
users: [{name: one, user: {token: "$(k -n nauvi-states create token one)"}}, {name: bad, user: {token: "not-a-token"}}],
contexts: [{name: limited, context: {cluster: k, user: one, namespace: nauvi-states}}, {name: refused, context: {cluster: k, user: bad}}, {name: gone, context: {cluster: gone, user: one}}]}
Y
go() { printf 'key cmd+k\ntext %s\nquiet\n' "$1"; [ -z "$2" ] || printf 'key enter\nwait %s\nquiet\n' "$2"; }
wrong() { shot 1-limited; printf 'key 2\nquiet\n'; shot 2-limited-pods; go gone; shot 3-palette; printf 'key enter\nwait 1500\nquiet\n'; shot 4-out-of-reach; go refused 1500; shot 5-refused; go limited 800; shot 6-back; }
empty() { go jobs 300; shot 1-no-jobs; printf 'key 2\nquiet\nkey /\ntext zzz\nquiet\n'; shot 2-no-hits; printf 'key escape\n'; go zzzzzz; shot 3-palette-no-hits; printf 'key escape\n'; go 'port forw' 300; shot 4-no-forwards; go 'helm rel' 800; shot 5-no-releases; go events 300; shot 6-events; }
shot() { echo "shot $out/$n-$1.png"; }
for part in wrong empty; do for look in 'dark 1280 800' 'light 1280 800' 'dark 760 480'; do
    read -r th w h <<< "$look"; n=$part-$th-$w d=$t/$n; mkdir -p "$d/cfg"
    printf '{"version":1,"theme":"%s","welcomed":true,"check_updates":false}' "$th" > "$d/cfg/settings.json"
    { printf 'size %s %s\nquiet\nwait 1000\nquiet\n' "$w" "$h"; $part; } > "$d/steps"
    [ $part = wrong ] && use=$t/kc || use=$kc
    env -i HOME="$d" TMPDIR="$TMPDIR" PATH=/usr/bin:/bin target/nauvi-desktop --kubeconfig "$use" --config-dir "$d/cfg" --play "$d/steps" > "$out/$n.log" 2>&1 || echo "$n failed, see $out/$n.log" &
done; wait; done  # three at a time: with more the GPU runs out of memory now and then
i=0
for f in "$out"/{wrong,empty}-*-[1-6]-*.png; do ffmpeg -v error -y -i "$f" -vf 'scale=640:400:force_original_aspect_ratio=decrease,pad=644:404:(ow-iw)/2:(oh-ih)/2:gray' "$t/$(printf %03d $i).png"; i=$((i + 1)); done
ffmpeg -v error -y -i "$t/%03d.png" -vf tile=6x6 -frames:v 1 -update 1 "$out/contact-sheet.png"
echo "$i pictures in $out"
