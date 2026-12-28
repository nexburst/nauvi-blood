#!/bin/sh
# Builds the command line for Linux on ARM from a Mac: target/linux/nauvi, one static file.
# Needs docker (for Alpine's musl and gcc's start files, once) and ld.lld on the PATH (`brew install lld`).
cd "$(dirname "$0")/.." || exit 1
command -v ld.lld >/dev/null || { echo "ld.lld is not on the PATH: brew install lld" >&2; exit 1; }
root=$PWD/target/linux/root lib=$PWD/target/linux/root/usr/lib/aarch64-linux-musl
if [ ! -f "$lib/crtend.o" ]; then
    mkdir -p "$lib" || exit 1
    docker run --rm --platform linux/arm64 -v "$lib:/out" alpine:3.22 \
        sh -c 'apk add -q musl-dev gcc && cp -L /usr/lib/*.a /usr/lib/*.o /usr/lib/gcc/*/*/*.a /usr/lib/gcc/*/*/*.o /out/' || exit 1
fi
scripts/blood pkg fetch >/dev/null || exit 1
BLOOD_MUSL_SYSROOT=$root LIBRARY_PATH=$lib scripts/blood build nauvi.main --release --target aarch64-linux-musl -o target/linux/nauvi
