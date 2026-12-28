#!/bin/sh
# Compares `nauvi mcp` of the Rust original with ours on the kind cluster: raw protocol lines (tools/list, broken and odd
# input), every read tool, 30 calls at once, and the write tools with the app's modes and RBAC in temporary namespaces.
# Ages, ids, pod names and the YAML parser's own words are masked. Exits 1 on a difference.
#
#   scripts/mcp.sh                              all of it
#   OURS=target/rust/nauvi scripts/mcp.sh       the original against itself
[ -n "$OURS" ] && { OURS=$(realpath "$OURS") || exit 1; export OURS; }
cd "$(dirname "$0")/mcp" || exit 1
out=$(mktemp -d) || exit 1
trap 'rm -rf "$out"' EXIT
for t in lines read burst write; do (python3 "$t.py" > "$out/$t" 2>&1; echo $? > "$out/$t.code") & done
wait
bad=0
for t in lines read burst write; do
    echo "$t: $(tail -1 "$out/$t")"
    [ "$(cat "$out/$t.code")" = 0 ] || { bad=1; grep -v '^  ok\|^ mode' "$out/$t"; }
done
exit $bad
