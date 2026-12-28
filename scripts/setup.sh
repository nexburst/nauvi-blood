#!/bin/bash
# Fetches what the comparisons need: the official nauvi v0.5.0 command line (target/rust/nauvi), the original's source
# (target/nauvi-source) and a kind cluster of two nodes with its demo objects (.100x/kind.kubeconfig). Does only what is
# still missing. Needs docker, git, curl and kubectl; ~/.kube/config is neither read nor written.
#
#   scripts/setup.sh [CLUSTER]             default: nauvi-blood
#   kind delete cluster --name nauvi-blood     to be rid of it
set -euo pipefail
cd "$(dirname "$0")/.."
name=${1:-nauvi-blood} kc=$PWD/.100x/kind.kubeconfig from=https://github.com/nexburst/nauvi tag=v0.5.0 kindv=v0.33.0
mkdir -p .100x target/rust target/tools
export PATH=$PWD/target/tools:$PATH

if [ ! -x target/rust/nauvi ]; then
    tar=nauvi-cli-$tag-aarch64-apple-darwin.tar.gz d=$(mktemp -d)
    curl -fsSL -o "$d/$tar" "$from/releases/download/$tag/$tar"
    curl -fsSL -o "$d/SHA256SUMS" "$from/releases/download/$tag/SHA256SUMS"
    (cd "$d" && grep " [*]\{0,1\}$tar\$" SHA256SUMS | shasum -a 256 -c -)
    tar -xzf "$d/$tar" -C "$d"
    install -m 755 "$(find "$d" -name nauvi -type f)" target/rust/nauvi
fi
[ -d target/nauvi-source ] || git clone -q --depth 1 --branch "$tag" "$from" target/nauvi-source

if ! command -v kind >/dev/null; then
    curl -fsSL -o target/tools/kind "https://github.com/kubernetes-sigs/kind/releases/download/$kindv/kind-darwin-arm64"
    echo "0c8c7dbe5e23594a198b786c4bc13dacc101fa6196b0cb0b23a1ca44e61f4b4f  target/tools/kind" | shasum -a 256 -c - || { rm target/tools/kind; exit 1; }
    chmod +x target/tools/kind
fi
if ! kind get clusters 2>/dev/null | grep -qx "$name"; then
    printf 'kind: Cluster\napiVersion: kind.x-k8s.io/v1alpha4\nnodes:\n  - role: control-plane\n  - role: worker\n' |
        kind create cluster --name "$name" --kubeconfig "$kc" --config -
fi
[ -f "$kc" ] || kind export kubeconfig --name "$name" --kubeconfig "$kc"

k() { kubectl --kubeconfig "$kc" --context "kind-$name" "$@"; }
at=target/nauvi-source/scripts/test-cluster
k apply -f $at/metrics-server.yaml -f $at/demo.yaml -f $at/trivy-vulnerabilityreports-crd.yaml -f $at/trivy-configauditreports-crd.yaml >/dev/null
# kind's kubelets sign their own certificates.
k -n kube-system get deploy metrics-server -o jsonpath='{.spec.template.spec.containers[0].args}' | grep -q kubelet-insecure-tls ||
    k -n kube-system patch deploy metrics-server --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]' >/dev/null
for d in kube-system/metrics-server demo/web demo/logger; do k -n "${d%/*}" rollout status "deploy/${d#*/}" --timeout=180s; done
ln -sf ../.100x/kind.kubeconfig target/kind.kubeconfig
echo "ready: target/rust/nauvi and the cluster of target/kind.kubeconfig"
