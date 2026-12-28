#!/bin/bash
# Builds the core benchmark of the original in a copy of its source:
# bench/build-rust.sh NAUVI_SOURCE WORK_DIR. The copy gets one public function (a kind with its
# columns, which the original only makes from a cluster's answer); the rest is untouched, and
# the original's own release profile (fat LTO, one codegen unit) builds it.
set -e
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$2/examples"
rsync -a --exclude target --exclude .git --exclude node_modules "$1/" "$2/"
mkdir -p "$2/examples"
cp "$here"/rust/*.rs "$2/examples/"
cat >> "$2/src/resources/mod.rs" <<'R'

pub fn bench_kind(group: &str, kind: &str, plural: &str) -> ResourceKind {
    let resource = ResourceRef {
        group: group.into(),
        version: "v1".into(),
        kind: kind.into(),
        plural: plural.into(),
        namespaced: true,
    };
    ResourceKind {
        id: resource.id(),
        label: String::new(),
        category: Category::Other,
        crd: false,
        verbs: vec![],
        short_names: vec![],
        columns: columns::columns_for(&resource, &[]),
        actions: vec![],
        resource,
    }
}
R
cd "$2" && "${CARGO:-cargo}" build --release --locked --example core_bench --example backend_bench
